import React from 'react';
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { MicroBumperData } from '../types';

interface MicroBumperProps {
  channelName: string;
  data: MicroBumperData;
}

export const MicroBumper: React.FC<MicroBumperProps> = ({ channelName, data }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const accent = accentMap[data.accent ?? 'primary'];

  const pop = spring({
    frame,
    fps,
    config: { damping: 12, stiffness: 240 },
  });

  const exitOpacity = interpolate(
    frame,
    [Math.max(0, durationInFrames - 6), durationInFrames],
    [1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  const scale = interpolate(pop, [0, 1], [0.84, 1]);
  const barWidth = interpolate(pop, [0, 1], [0, 320]);

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(135deg, #0F172A 0%, #1E293B 55%, #0F172A 100%)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        fontFamily: theme.fonts.sans,
        opacity: exitOpacity,
      }}
    >
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage: 'radial-gradient(rgba(250, 204, 21, 0.16) 2px, transparent 2px)',
          backgroundSize: '36px 36px',
        }}
      />

      <div
        style={{
          transform: `scale(${scale})`,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 20,
          zIndex: 2,
        }}
      >
        <div
          style={{
            backgroundColor: theme.colors.popYellow,
            color: theme.colors.ink,
            fontSize: 22,
            fontWeight: 900,
            padding: '8px 26px',
            borderRadius: theme.radius.pill,
            border: `3px solid #FFFFFF`,
            letterSpacing: 1.5,
            boxShadow: '6px 6px 0px rgba(0,0,0,0.45)',
          }}
        >
          {data.badge}
        </div>

        <div
          style={{
            fontSize: (data.headline ?? channelName).length > 10 ? 64 : 78,
            fontWeight: 900,
            color: '#FFFFFF',
            letterSpacing: 2,
            textShadow: `6px 6px 0px ${accent.main}`,
            textAlign: 'center',
            maxWidth: 1520,
            lineHeight: 1.2,
          }}
        >
          {data.headline ?? channelName}
        </div>

        <div
          style={{
            width: barWidth,
            height: 8,
            borderRadius: 999,
            backgroundColor: accent.main,
            boxShadow: `0 0 18px ${accent.main}`,
          }}
        />

        <div
          style={{
            fontSize: 30,
            fontWeight: 700,
            color: '#E2E8F0',
            letterSpacing: 1,
          }}
        >
          {data.tagline}
        </div>
      </div>
    </AbsoluteFill>
  );
};
