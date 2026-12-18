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
import type { BrollHookClip, BrollHookData } from '../types';

const SingleBrollClip: React.FC<{
  clip: BrollHookClip;
  clipDurationFrames: number;
}> = ({ clip, clipDurationFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const progress = Math.min(1, frame / Math.max(1, clipDurationFrames));
  const motion = clip.motion ?? 'push-in';

  let scale = 1.04;
  let tx = 0;
  let ty = 0;

  if (motion === 'push-in') {
    scale = interpolate(progress, [0, 1], [1.03, 1.13]);
    ty = interpolate(progress, [0, 1], [4, -6]);
  } else if (motion === 'pan-right') {
    scale = 1.1;
    tx = interpolate(progress, [0, 1], [-24, 24]);
  } else if (motion === 'pan-left') {
    scale = 1.1;
    tx = interpolate(progress, [0, 1], [24, -24]);
  } else if (motion === 'handheld') {
    scale = interpolate(progress, [0, 1], [1.05, 1.12]);
    tx = Math.sin(frame / 14) * 10;
    ty = Math.cos(frame / 18) * 7;
  }

  const fadeIn = interpolate(frame, [0, 5], [0, 1], {
    extrapolateRight: 'clamp',
  });

  const labelPop = spring({
    frame: Math.max(0, frame - 3),
    fps,
    config: { damping: 14, stiffness: 200 },
  });

  return (
    <AbsoluteFill style={{ opacity: fadeIn, overflow: 'hidden', backgroundColor: '#0F172A' }}>
      {clip.videoPath ? (
        <OffthreadVideo
          src={staticFile(clip.videoPath)}
          muted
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
      ) : null}

      {/* Subtle bottom cinematic gradient so bilingual subtitles stay crisp */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'linear-gradient(180deg, rgba(15,23,42,0.28) 0%, rgba(15,23,42,0.0) 28%, rgba(15,23,42,0.06) 66%, rgba(15,23,42,0.68) 100%)',
          pointerEvents: 'none',
        }}
      />

      {/* Contextual scene pill in top-left */}
      {clip.label && (
        <div
          style={{
            position: 'absolute',
            top: 94,
            left: 52,
            transform: `translateY(${interpolate(labelPop, [0, 1], [14, 0])}px) scale(${interpolate(labelPop, [0, 1], [0.92, 1])})`,
            opacity: labelPop,
            backgroundColor: theme.colors.popYellow,
            color: theme.colors.ink,
            border: `3px solid ${theme.colors.ink}`,
            boxShadow: '5px 5px 0px #0F172A',
            borderRadius: theme.radius.pill,
            padding: '8px 22px',
            fontSize: 24,
            fontWeight: 900,
            fontFamily: theme.fonts.sans,
          }}
        >
          {clip.label}
        </div>
      )}
    </AbsoluteFill>
  );
};

export const BrollHookScene: React.FC<{
  data: BrollHookData;
  channelName: string;
}> = ({ data, channelName }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const heroEndSec = data.heroOverlay?.endSec ?? 3.4;
  const heroEndFrames = Math.round(heroEndSec * fps);
  const heroPop = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 220 },
  });
  const heroExit = interpolate(
    frame,
    [Math.max(1, heroEndFrames - 8), heroEndFrames],
    [1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  return (
    <AbsoluteFill style={{ backgroundColor: '#0F172A', fontFamily: theme.fonts.sans }}>
      {data.clips.map((clip, idx) => {
        const from = Math.round(clip.startSec * fps);
        const durationInFrames = Math.max(1, Math.round((clip.endSec - clip.startSec) * fps));
        return (
          <Sequence key={idx} from={from} durationInFrames={durationInFrames}>
            {idx > 0 && <Audio src={staticFile('sfx/whoosh.mp3')} volume={0.14} />}
            <SingleBrollClip clip={clip} clipDurationFrames={durationInFrames} />
          </Sequence>
        );
      })}

      {/* Optional First-3-Second Result Hook Overlay: [最大數字] + [一句結果] */}
      {data.heroOverlay && frame < heroEndFrames && (
        <>
          <Sequence from={0} durationInFrames={18}>
            <Audio src={staticFile('sfx/pop.mp3')} volume={0.34} />
          </Sequence>
          <div
            style={{
              position: 'absolute',
              inset: 0,
              zIndex: 12,
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center',
              paddingBottom: 90,
              pointerEvents: 'none',
              opacity: Math.min(1, heroPop * 1.4) * heroExit,
              transform: `scale(${interpolate(heroPop, [0, 1], [0.78, 1])})`,
            }}
          >
            <div
              style={{
                backgroundColor: theme.colors.popYellow,
                color: theme.colors.ink,
                border: `5px solid ${theme.colors.ink}`,
                boxShadow: '10px 10px 0px #0F172A',
                borderRadius: 28,
                padding: '12px 44px',
                fontSize: 96,
                fontWeight: 900,
                letterSpacing: 2,
                lineHeight: 1.05,
                transform: 'rotate(-1.8deg)',
              }}
            >
              {data.heroOverlay.bigStat}
            </div>
            <div
              style={{
                marginTop: 18,
                backgroundColor: 'rgba(15, 23, 42, 0.94)',
                color: '#FFFFFF',
                border: '4px solid #FFFFFF',
                boxShadow: '8px 8px 0px rgba(0, 0, 0, 0.5)',
                borderRadius: theme.radius.pill,
                padding: '12px 38px',
                fontSize: 38,
                fontWeight: 900,
                letterSpacing: 0.8,
              }}
            >
              {data.heroOverlay.resultLine}
            </div>
          </div>
        </>
      )}

      {/* Persistent Brand Badge in Top-Left */}
      <div
        style={{
          position: 'absolute',
          top: 28,
          left: 52,
          zIndex: 10,
          display: 'flex',
          alignItems: 'center',
          gap: 12,
        }}
      >
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: 10,
            backgroundColor: 'rgba(15, 23, 42, 0.92)',
            color: '#FFFFFF',
            padding: '6px 20px 6px 12px',
            borderRadius: theme.radius.pill,
            border: '2.5px solid #FACC15',
            boxShadow: '4px 4px 0px #0F172A',
          }}
        >
          <Img
            src={staticFile('branding/logo-transparent-1024x1024.png')}
            style={{ width: 32, height: 32, objectFit: 'contain' }}
          />
          <span style={{ fontSize: 19, fontWeight: 900, letterSpacing: 0.5 }}>{channelName}</span>
        </div>

        {data.topTag && (
          <div
            style={{
              backgroundColor: 'rgba(255, 255, 255, 0.94)',
              color: theme.colors.ink,
              border: '2.5px solid #0F172A',
              boxShadow: '3px 3px 0px #0F172A',
              padding: '6px 16px',
              borderRadius: theme.radius.pill,
              fontSize: 17,
              fontWeight: 800,
            }}
          >
            {data.topTag}
          </div>
        )}
      </div>
    </AbsoluteFill>
  );
};
