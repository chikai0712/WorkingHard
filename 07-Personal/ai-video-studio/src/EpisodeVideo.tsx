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
import { AnalogyStage } from './components/AnalogyStage';
import { BeforeAfterSplit } from './components/BeforeAfterSplit';
import { BenchmarkProofCard } from './components/BenchmarkProofCard';
import { BrollHookScene } from './components/BrollHookScene';
import { ChannelIntro } from './components/ChannelIntro';
import { ChannelOutro } from './components/ChannelOutro';
import { ChecklistCard } from './components/ChecklistCard';
import { ColdWaterCard } from './components/ColdWaterCard';
import { CoverBillboardScene, type CoverBillboardData } from './components/CoverBillboardScene';
import { CutawayOverlay } from './components/CutawayOverlay';
import { DemoVideoFrame } from './components/DemoVideoFrame';
import { ExplainerLayout } from './components/ExplainerLayout';
import { ExploitChainCard } from './components/ExploitChainCard';
import { ImpactMeterCard } from './components/ImpactMeterCard';
import { KenBurnsEvidenceLayer } from './components/KenBurnsEvidenceLayer';
import { KeyMetricsCard } from './components/KeyMetricsCard';
import { MappingBoardCard } from './components/MappingBoardCard';
import { MascotOverlay } from './components/MascotOverlay';
import { MicroBumper } from './components/MicroBumper';
import { MythVsFactCard } from './components/MythVsFactCard';
import { NewsAlertCard } from './components/NewsAlertCard';
import { OomLongjmpDiagram } from './components/OomLongjmpDiagram';
import { OutroSummaryCard } from './components/OutroSummaryCard';
import { PatchMatrixCard } from './components/PatchMatrixCard';
import { PhoneChatMockup } from './components/PhoneChatMockup';
import { SubtitleBar } from './components/SubtitleBar';
import { TutorialStepCard } from './components/TutorialStepCard';
import { VideoStoryCard } from './components/VideoStoryCard';
import { WorkerUafDiagram } from './components/WorkerUafDiagram';
import type {
  AnalogyStageData,
  BeforeAfterSplitData,
  BenchmarkProofData,
  BrollHookData,
  CaptionCue,
  ChannelIntroData,
  ChannelOutroData,
  ChecklistData,
  ColdWaterData,
  DemoTerminalData,
  DiagramMetaData,
  EpisodeConfig,
  ExploitChainData,
  ImpactMeterData,
  KenBurnsEvidenceData,
  KeyMetricsData,
  MappingBoardData,
  MicroBumperData,
  MythVsFactData,
  NewsAlertData,
  OutroData,
  PatchMatrixData,
  PhoneChatMockupData,
  SceneConfig,
  TutorialStepData,
  VideoStoryData,
} from './types';

const renderSceneBody = (
  scene: SceneConfig,
  sceneFrames: number,
  channelName: string
): React.ReactNode => {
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
    case 'micro-bumper':
      return (
        <MicroBumper
          channelName={channelName}
          data={scene.data as unknown as MicroBumperData}
        />
      );
    case 'cover-billboard':
      return <CoverBillboardScene data={scene.data as unknown as CoverBillboardData} />;
    case 'channel-intro':
      return (
        <ChannelIntro
          channelName={channelName}
          data={scene.data as unknown as ChannelIntroData}
        />
      );
    case 'channel-outro':
      return (
        <ChannelOutro
          channelName={channelName}
          data={scene.data as unknown as ChannelOutroData}
        />
      );
    case 'tutorial-step':
      return (
        <TutorialStepCard
          data={scene.data as unknown as TutorialStepData}
          sceneFrames={sceneFrames}
        />
      );
    case 'before-after':
      return <BeforeAfterSplit data={scene.data as unknown as BeforeAfterSplitData} />;
    case 'analogy-stage':
      return (
        <AnalogyStage
          data={scene.data as unknown as AnalogyStageData}
          sceneFrames={sceneFrames}
        />
      );
    case 'phone-chat':
      return <PhoneChatMockup data={scene.data as unknown as PhoneChatMockupData} />;
    case 'impact-meter':
      return <ImpactMeterCard data={scene.data as unknown as ImpactMeterData} />;
    case 'myth-vs-fact':
      return <MythVsFactCard data={scene.data as unknown as MythVsFactData} />;
    case 'evidence-layer':
      return <KenBurnsEvidenceLayer data={scene.data as unknown as KenBurnsEvidenceData} />;
    case 'broll-hook':
      return (
        <BrollHookScene
          data={scene.data as unknown as BrollHookData}
          channelName={channelName}
        />
      );
    case 'benchmark-proof':
      return <BenchmarkProofCard data={scene.data as unknown as BenchmarkProofData} />;
    case 'cold-water':
      return (
        <ColdWaterCard
          data={scene.data as unknown as ColdWaterData}
          sceneFrames={sceneFrames}
        />
      );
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

  let cursor = 0;
  const scheduled = activeScenes.map((scene) => {
    const startFrame = cursor;
    const frames = Math.round(scene.durationSec * fps);
    cursor += frames;
    return { scene, startFrame, frames };
  });

  const mergedInlineCaptions: CaptionCue[] = scheduled.flatMap(
    ({ scene, startFrame }) => {
      const offsetSec = startFrame / fps;
      return scene.captions.map((c) => ({
        startSec: offsetSec + c.startSec,
        endSec: offsetSec + c.endSec,
        text: c.text,
        en: c.en,
      }));
    }
  );

  const captions = externalCaptions ?? mergedInlineCaptions;
  const currentTimeSec = globalFrame / fps;
  const hasPerSceneAudio = activeScenes.some((s) => Boolean(s.audioPath));

  // Auto-ducking: lower BGM under voiceover, lift gently in micro-pauses & bumpers
  const isSpeaking = captions.some(
    (c) => currentTimeSec >= c.startSec - 0.12 && currentTimeSec <= c.endSec + 0.12
  );
  const bgmVolume = isSpeaking ? 0.08 : 0.15;

  return (
    <AbsoluteFill>
      {episode.bgmPath && (
        <Loop durationInFrames={Math.round(90 * fps)}>
          <Audio src={staticFile(episode.bgmPath)} volume={bgmVolume} />
        </Loop>
      )}
      {!hasPerSceneAudio && episode.audioPath && !onlySceneIds && (
        <Audio src={staticFile(episode.audioPath)} />
      )}

      {scheduled.map(({ scene, startFrame, frames }, idx) => {
        const isFullBleed =
          scene.type === 'micro-bumper' ||
          scene.type === 'cover-billboard' ||
          scene.type === 'channel-intro' ||
          scene.type === 'channel-outro' ||
          scene.type === 'broll-hook' ||
          Boolean(scene.hideChrome);
        const sfxToPlay =
          scene.sfxPath ??
          (idx > 0 && !isFullBleed ? episode.transitionSfxPath : null);
        const sfxVol = scene.type === 'micro-bumper' ? 0.26 : 0.14;

        return (
          <Sequence key={scene.id} from={startFrame} durationInFrames={frames}>
            {scene.audioPath && <Audio src={staticFile(scene.audioPath)} />}
            {sfxToPlay && <Audio src={staticFile(sfxToPlay)} volume={sfxVol} />}

            {isFullBleed ? (
              renderSceneBody(scene, frames, episode.channelName)
            ) : (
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
                {renderSceneBody(scene, frames, episode.channelName)}
              </ExplainerLayout>
            )}
            {scene.cutaways && scene.cutaways.length > 0 && (
              <CutawayOverlay
                cutaways={scene.cutaways}
                channelName={episode.channelName}
              />
            )}
          </Sequence>
        );
      })}

      {/* Optional Global Corner Mascot Overlay (Circular PiP, above SubtitleBar) */}
      {(() => {
        if (!episode.mascot?.enabled) return null;
        const activeEntry = scheduled.find(
          (entry) =>
            globalFrame >= entry.startFrame &&
            globalFrame < entry.startFrame + entry.frames
        );
        if (!activeEntry) return null;
        const { scene, startFrame } = activeEntry;
        const isBumperLike =
          scene.type === 'micro-bumper' ||
          scene.type === 'cover-billboard' ||
          scene.type === 'channel-intro' ||
          scene.type === 'channel-outro';
        const defaultMood = isBumperLike
          ? 'hidden'
          : scene.type === 'cold-water'
            ? 'warn'
            : 'explain';
        const mood = scene.mascotMood ?? defaultMood;
        if (mood === 'hidden') return null;

        return (
          <MascotOverlay
            config={episode.mascot}
            mood={mood}
            isSpeaking={isSpeaking}
            sceneLocalFrame={Math.max(0, globalFrame - startFrame)}
          />
        );
      })()}

      <SubtitleBar captions={captions} currentTimeSec={currentTimeSec} />
    </AbsoluteFill>
  );
};
