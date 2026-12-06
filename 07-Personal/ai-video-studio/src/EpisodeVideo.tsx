import React, { useEffect, useState } from 'react';
import {
  AbsoluteFill,
  Audio,
  Loop,
  Sequence,
  continueRender,
  delayRender,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { ChecklistCard } from './components/ChecklistCard';
import { DemoVideoFrame } from './components/DemoVideoFrame';
import { ExplainerLayout } from './components/ExplainerLayout';
import { ExploitChainCard } from './components/ExploitChainCard';
import { KeyMetricsCard } from './components/KeyMetricsCard';
import { MappingBoardCard } from './components/MappingBoardCard';
import { NewsAlertCard } from './components/NewsAlertCard';
import { OomLongjmpDiagram } from './components/OomLongjmpDiagram';
import { OutroSummaryCard } from './components/OutroSummaryCard';
import { PatchMatrixCard } from './components/PatchMatrixCard';
import { SubtitleBar } from './components/SubtitleBar';
import { VideoStoryCard } from './components/VideoStoryCard';
import { WorkerUafDiagram } from './components/WorkerUafDiagram';
import type {
  CaptionCue,
  ChecklistData,
  DemoTerminalData,
  DiagramMetaData,
  EpisodeConfig,
  ExploitChainData,
  KeyMetricsData,
  MappingBoardData,
  NewsAlertData,
  OutroData,
  PatchMatrixData,
  SceneConfig,
  VideoStoryData,
} from './types';

const renderSceneBody = (scene: SceneConfig, sceneFrames: number): React.ReactNode => {
  switch (scene.type) {
    case 'news-alert':
      return <NewsAlertCard data={scene.data as unknown as NewsAlertData} />;
    case 'mapping-board':
      return <MappingBoardCard data={scene.data as unknown as MappingBoardData} />;
    case 'key-metrics':
      return <KeyMetricsCard data={scene.data as unknown as KeyMetricsData} />;
    case 'video-story':
      return <VideoStoryCard data={scene.data as unknown as VideoStoryData} />;
    case 'oom-diagram':
      return <OomLongjmpDiagram data={scene.data as unknown as DiagramMetaData} />;
    case 'uaf-diagram':
      return <WorkerUafDiagram data={scene.data as unknown as DiagramMetaData} />;
    case 'exploit-chain':
      return <ExploitChainCard data={scene.data as unknown as ExploitChainData} />;
    case 'demo-terminal':
      return (
        <DemoVideoFrame
          data={scene.data as unknown as DemoTerminalData}
          sceneFrames={sceneFrames}
        />
      );
    case 'patch-matrix':
      return <PatchMatrixCard data={scene.data as unknown as PatchMatrixData} />;
    case 'checklist':
      return <ChecklistCard data={scene.data as unknown as ChecklistData} />;
    case 'outro':
      return <OutroSummaryCard data={scene.data as unknown as OutroData} />;
    default:
      return null;
  }
};

export type EpisodeVideoProps = {
  episode: EpisodeConfig;
  onlySceneIds?: string[];
};

export const EpisodeVideo: React.FC<EpisodeVideoProps> = ({
  episode,
  onlySceneIds,
}) => {
  const globalFrame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const [externalCaptions, setExternalCaptions] = useState<CaptionCue[] | null>(null);

  useEffect(() => {
    if (!episode.captionsPath) return;
    const handle = delayRender('Load external captions JSON');
    fetch(staticFile(episode.captionsPath))
      .then((res) => res.json())
      .then((json: CaptionCue[]) => {
        setExternalCaptions(json);
        continueRender(handle);
      })
      .catch(() => {
        setExternalCaptions(null);
        continueRender(handle);
      });
  }, [episode.captionsPath]);

  const activeScenes = onlySceneIds
    ? episode.scenes.filter((s) => onlySceneIds.includes(s.id))
    : episode.scenes;

  // Build relative sequence timeline automatically so changing one scene's duration never breaks downstream frames
  let cursor = 0;
  const scheduled = activeScenes.map((scene) => {
    const startFrame = cursor;
    const frames = Math.round(scene.durationSec * fps);
    cursor += frames;
    return { scene, startFrame, frames };
  });

  // Merge inline captions into global time coordinates when no external Whisper captions JSON is set
  const mergedInlineCaptions: CaptionCue[] = scheduled.flatMap(
    ({ scene, startFrame }) => {
      const offsetSec = startFrame / fps;
      return scene.captions.map((c) => ({
        startSec: offsetSec + c.startSec,
        endSec: offsetSec + c.endSec,
        text: c.text,
      }));
    }
  );

  const captions = externalCaptions ?? mergedInlineCaptions;
  const currentTimeSec = globalFrame / fps;

  const hasPerSceneAudio = activeScenes.some((s) => Boolean(s.audioPath));

  return (
    <AbsoluteFill>
      {episode.bgmPath && (
        <Loop durationInFrames={Math.round(90 * fps)}>
          <Audio src={staticFile(episode.bgmPath)} volume={0.11} />
        </Loop>
      )}
      {!hasPerSceneAudio && episode.audioPath && !onlySceneIds && (
        <Audio src={staticFile(episode.audioPath)} />
      )}

      {scheduled.map(({ scene, startFrame, frames }) => (
        <Sequence key={scene.id} from={startFrame} durationInFrames={frames}>
          {scene.audioPath && <Audio src={staticFile(scene.audioPath)} />}
          <ExplainerLayout
            channelName={episode.channelName}
            episodeTag={episode.episodeTag}
            sceneTitle={scene.title}
            sceneSubtitle={scene.subtitle}
            popStamp={scene.popStamp}
            chapters={episode.chapters}
            activeChapterId={scene.chapterId}
            globalFrame={globalFrame}
            totalFrames={durationInFrames}
          >
            {renderSceneBody(scene, frames)}
          </ExplainerLayout>
        </Sequence>
      ))}

      <SubtitleBar captions={captions} currentTimeSec={currentTimeSec} />
    </AbsoluteFill>
  );
};
