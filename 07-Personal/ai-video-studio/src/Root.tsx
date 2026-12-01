import React from 'react';
import { Composition } from 'remotion';
import ep01Raw from '../episodes/ep01-php2shell/episode.json';
import { EpisodeVideo } from './EpisodeVideo';
import type { EpisodeConfig } from './types';

const ep01 = ep01Raw as EpisodeConfig;

const sumFrames = (sceneIds?: string[]): number => {
  const list = sceneIds
    ? ep01.scenes.filter((s) => sceneIds.includes(s.id))
    : ep01.scenes;
  return list.reduce((acc, s) => acc + Math.round(s.durationSec * ep01.fps), 0);
};

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* Complete 5-minute Episode 01 */}
      <Composition
        id="EP01-PHP2Shell-Full"
        component={EpisodeVideo}
        durationInFrames={sumFrames()}
        fps={ep01.fps}
        width={ep01.width}
        height={ep01.height}
        defaultProps={{
          episode: ep01,
        }}
      />

      {/* Quick Highlight Preview (Hardcore Tech -> "都聽不懂對不對?!" Pivot + Mapping -> Kitchen Skit) */}
      <Composition
        id="EP01-PHP2Shell-Preview"
        component={EpisodeVideo}
        durationInFrames={sumFrames(['S01', 'S02', 'S03'])}
        fps={ep01.fps}
        width={ep01.width}
        height={ep01.height}
        defaultProps={{
          episode: ep01,
          onlySceneIds: ['S01', 'S02', 'S03'],
        }}
      />

      {/* Individual Scene Compositions for rapid tweaking in Remotion Studio */}
      {ep01.scenes.map((scene) => (
        <Composition
          key={scene.id}
          id={`EP01-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep01.fps)}
          fps={ep01.fps}
          width={ep01.width}
          height={ep01.height}
          defaultProps={{
            episode: ep01,
            onlySceneIds: [scene.id],
          }}
        />
      ))}
    </>
  );
};
