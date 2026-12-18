import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { theme } from '../theme';
import type { CutawayClip } from '../types';

const SingleCutaway: React.FC<{
  clip: CutawayClip;
  durationFrames: number;
  channelName: string;
}> = ({ clip, durationFrames, channelName }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const layout = clip.layout ?? 'fullscreen';
  const fadeFrames = Math.min(6, Math.max(2, Math.floor(durationFrames / 6)));
  const opacity = interpolate(
    frame,
    [0, fadeFrames, Math.max(fadeFrames + 1, durationFrames - fadeFrames), durationFrames],
    [0, 1, 1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  const progress = Math.min(1, frame / Math.max(1, durationFrames));
  const motion = clip.motion ?? 'push-in';

  let scale = 1.04;
  let tx = 0;
  let ty = 0;
  if (motion === 'push-in') {
    scale = interpolate(progress, [0, 1], [1.02, 1.12]);
    ty = interpolate(progress, [0, 1], [3, -5]);
  } else if (motion === 'pan-right') {
    scale = 1.1;
    tx = interpolate(progress, [0, 1], [-22, 22]);
  } else if (motion === 'pan-left') {
    scale = 1.1;
    tx = interpolate(progress, [0, 1], [22, -22]);
  } else if (motion === 'handheld') {
    scale = interpolate(progress, [0, 1], [1.04, 1.1]);
    tx = Math.sin(frame / 14) * 8;
    ty = Math.cos(frame / 18) * 6;
  }

  const labelPop = spring({
    frame: Math.max(0, frame - 2),
    fps,
    config: { damping: 14, stiffness: 200 },
  });

  const mediaNode = clip.videoPath ? (
    <OffthreadVideo
      src={staticFile(clip.videoPath)}
      muted
      startFrom={Math.round((clip.videoStartFromSec ?? 0) * fps)}
      style={{ width: '100%', height: '100%', objectFit: 'cover' }}
    />
  ) : clip.imagePath ? (
    <Img
      src={staticFile(clip.imagePath)}
      style={{
        width: '100%',
        height: '100%',
        objectFit: 'cover',
        transform: `scale(${scale}) translate(${tx}px, ${ty}px)`,
      }}
    />
  ) : null;

  if (!mediaNode) return null;

  if (layout === 'pip') {
    const pipPop = spring({
      frame,
      fps,
      config: { damping: 14, stiffness: 185 },
    });
    return (
      <div
        style={{
          position: 'absolute',
          top: 150,
          right: 48,
          width: 680,
          height: 382,
          borderRadius: 24,
          overflow: 'hidden',
          border: `4px solid ${theme.colors.ink}`,
          boxShadow: '10px 10px 0px rgba(15,23,42,0.85)',
          backgroundColor: '#0F172A',
          opacity,
          transform: `translateY(${interpolate(pipPop, [0, 1], [24, 0])}px) scale(${interpolate(pipPop, [0, 1], [0.94, 1])})`,
          zIndex: 25,
        }}
      >
        {clip.playSfx !== false && (
          <Audio src={staticFile('sfx/whoosh.mp3')} volume={0.09} />
        )}
        {mediaNode}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background:
              'linear-gradient(180deg, rgba(15,23,42,0.18) 0%, rgba(15,23,42,0) 40%, rgba(15,23,42,0.55) 100%)',
            pointerEvents: 'none',
          }}
        />
        {clip.label && (
          <div
            style={{
              position: 'absolute',
              left: 16,
              bottom: 14,
              backgroundColor: theme.colors.popYellow,
              color: theme.colors.ink,
              border: `2.5px solid ${theme.colors.ink}`,
              borderRadius: theme.radius.pill,
              padding: '5px 14px',
              fontSize: 18,
              fontWeight: 900,
              fontFamily: theme.fonts.sans,
            }}
          >
            {clip.label}
          </div>
        )}
      </div>
    );
  }

  // Fullscreen documentary cutaway (sits below MascotOverlay & SubtitleBar)
  return (
    <AbsoluteFill
      style={{
        opacity,
        overflow: 'hidden',
        backgroundColor: '#0F172A',
        zIndex: 25,
      }}
    >
      {clip.playSfx !== false && (
        <Audio src={staticFile('sfx/whoosh.mp3')} volume={0.1} />
      )}
      {mediaNode}

      {/* Cinematic top/bottom vignette so bilingual subtitles remain crisp */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'linear-gradient(180deg, rgba(15,23,42,0.34) 0%, rgba(15,23,42,0.0) 26%, rgba(15,23,42,0.08) 65%, rgba(15,23,42,0.72) 100%)',
          pointerEvents: 'none',
        }}
      />

      {/* Brand pill in top-left for visual continuity */}
      <div
        style={{
          position: 'absolute',
          top: 26,
          left: 44,
          display: 'flex',
          alignItems: 'center',
          gap: 12,
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 8,
            backgroundColor: 'rgba(15, 23, 42, 0.86)',
            border: '2.5px solid #FACC15',
            borderRadius: theme.radius.pill,
            padding: '5px 15px 5px 10px',
            boxShadow: '0 4px 12px rgba(0,0,0,0.35)',
          }}
        >
          <Img
            src={staticFile('branding/logo-transparent-1024x1024.png')}
            style={{ width: 28, height: 28, objectFit: 'contain' }}
          />
          <span
            style={{
              color: '#FACC15',
              fontSize: 19,
              fontWeight: 900,
              fontFamily: theme.fonts.sans,
              letterSpacing: 0.4,
            }}
          >
            {channelName}
          </span>
        </div>

        {clip.label && (
          <div
            style={{
              transform: `translateY(${interpolate(labelPop, [0, 1], [10, 0])}px) scale(${interpolate(labelPop, [0, 1], [0.94, 1])})`,
              opacity: labelPop,
              backgroundColor: theme.colors.popYellow,
              color: theme.colors.ink,
              border: `3px solid ${theme.colors.ink}`,
              boxShadow: '4px 4px 0px #0F172A',
              borderRadius: theme.radius.pill,
              padding: '6px 18px',
              fontSize: 21,
              fontWeight: 900,
              fontFamily: theme.fonts.sans,
            }}
          >
            {clip.label}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};

export const CutawayOverlay: React.FC<{
  cutaways?: CutawayClip[];
  channelName: string;
}> = ({ cutaways, channelName }) => {
  const { fps } = useVideoConfig();
  if (!cutaways || cutaways.length === 0) return null;

  return (
    <>
      {cutaways.map((clip, idx) => {
        const from = Math.max(0, Math.round(clip.startSec * fps));
        const durationFrames = Math.max(
          1,
          Math.round((clip.endSec - clip.startSec) * fps)
        );
        return (
          <Sequence
            key={`cutaway-${idx}-${from}`}
            from={from}
            durationInFrames={durationFrames}
          >
            <SingleCutaway
              clip={clip}
              durationFrames={durationFrames}
              channelName={channelName}
            />
          </Sequence>
        );
      })}
    </>
  );
};
