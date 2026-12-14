import React from 'react';
import { AbsoluteFill, Audio, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { ChannelIntroData } from '../types';

interface ChannelIntroProps {
  channelName: string;
  data: ChannelIntroData;
}

/**
 * Reusable Fixed Channel Intro Animation (~4.5s) placed at 00:00.
 * Features signature channel hook: 「十分鐘讓你了解最新的 AI」 + kinetic brand animation.
 */
export const ChannelIntro: React.FC<ChannelIntroProps> = ({ channelName, data }) => {
  const frame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();
  const accent = accentMap[data.accent ?? 'primary'];

  const badgePop = spring({ frame, fps, config: { damping: 12, stiffness: 220 } });
  const hookPop = spring({ frame: Math.max(0, frame - 10), fps, config: { damping: 13, stiffness: 195 } });
  const brandPop = spring({ frame: Math.max(0, frame - 24), fps, config: { damping: 14, stiffness: 185 } });
  const pillsPop = spring({ frame: Math.max(0, frame - 38), fps, config: { damping: 13, stiffness: 190 } });

  const exitOpacity = interpolate(
    frame,
    [Math.max(0, durationInFrames - 8), durationInFrames],
    [1, 0],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  const ringRotate = frame * 2.2;
  const lineW = interpolate(hookPop, [0, 1], [0, 680]);
  const pulse = 1 + Math.sin(frame * 0.16) * 0.03;

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(135deg, #0B1120 0%, #172554 52%, #0F172A 100%)',
        display: 'flex',
        flexDirection: 'column',
        alignItems: 'center',
        justifyContent: 'center',
        fontFamily: theme.fonts.sans,
        opacity: exitOpacity,
        overflow: 'hidden',
      }}
    >
      <Audio src={staticFile('sfx/bumper.mp3')} volume={0.34} />

      {/* Subtle pop halftone dot grid */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage: 'radial-gradient(rgba(250, 204, 21, 0.16) 2px, transparent 2px)',
          backgroundSize: '36px 36px',
        }}
      />

      {/* Dynamic Rotating Orbital Rings */}
      <div
        style={{
          position: 'absolute',
          width: 860,
          height: 860,
          borderRadius: 999,
          border: '3px dashed rgba(250, 204, 21, 0.25)',
          transform: `rotate(${ringRotate}deg) scale(${interpolate(badgePop, [0, 1], [0.6, 1])})`,
        }}
      />
      <div
        style={{
          position: 'absolute',
          width: 620,
          height: 620,
          borderRadius: 999,
          border: '3px solid rgba(59, 130, 246, 0.30)',
          transform: `rotate(${-ringRotate * 1.4}deg) scale(${interpolate(badgePop, [0, 1], [0.5, 1])})`,
        }}
      />

      {/* Center Brand Stage */}
      <div
        style={{
          zIndex: 4,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 20,
        }}
      >
        {/* Official Channel Hero Logo + Brand Badge */}
        <div
          style={{
            transform: `scale(${interpolate(badgePop, [0, 1], [0.5, 1])})`,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            gap: 12,
          }}
        >
          <Img
            src={staticFile('branding/logo-transparent-1024x1024.png')}
            style={{
              width: 196,
              height: 196,
              objectFit: 'contain',
              filter: 'drop-shadow(0 0 28px rgba(56, 189, 248, 0.72))',
              transform: `scale(${pulse})`,
            }}
          />
          <div
            style={{
              backgroundColor: '#09122B',
              color: theme.colors.popYellow,
              fontSize: 32,
              fontWeight: 900,
              padding: '8px 34px',
              borderRadius: 999,
              border: `4px solid ${theme.colors.popYellow}`,
              boxShadow: '6px 6px 0px rgba(0,0,0,0.55)',
              letterSpacing: 2.5,
            }}
          >
            {channelName}
          </div>
        </div>

        {/* Giant Hero Signature Slogan: 「十分鐘讓你了解最新的 AI」 */}
        <div
          style={{
            opacity: Math.min(1, hookPop * 1.4),
            transform: `translateY(${interpolate(hookPop, [0, 1], [28, 0])}px) scale(${pulse})`,
            fontSize: 88,
            fontWeight: 900,
            color: '#FFFFFF',
            letterSpacing: 3,
            paintOrder: 'stroke fill',
            WebkitTextStroke: '10px #0F172A',
            textShadow: `8px 8px 0px ${accent.main}`,
            textAlign: 'center',
          }}
        >
          {data.tagline}
        </div>

        {/* Kinetic Progress Accent Bar */}
        <div
          style={{
            width: lineW,
            height: 10,
            borderRadius: 999,
            background: `linear-gradient(90deg, ${theme.colors.popYellow}, ${accent.main}, #34D399)`,
            boxShadow: `0 0 24px ${accent.main}`,
          }}
        />

        {/* Sub-intro description */}
        <div
          style={{
            opacity: Math.min(1, brandPop * 1.4),
            transform: `translateY(${interpolate(brandPop, [0, 1], [16, 0])}px)`,
            fontSize: 30,
            fontWeight: 800,
            color: '#E2E8F0',
            letterSpacing: 1,
          }}
        >
          {data.badge}
        </div>

        {/* 3 Fixed Pillar Chips */}
        <div
          style={{
            display: 'flex',
            gap: 18,
            marginTop: 8,
            opacity: Math.min(1, pillsPop * 1.4),
            transform: `translateY(${interpolate(pillsPop, [0, 1], [18, 0])}px)`,
          }}
        >
          {(data.pillars ?? ['最新 AI 實戰', '手把手畫面設定', '防個資外洩避坑']).map((p, idx) => (
            <div
              key={idx}
              style={{
                backgroundColor: 'rgba(15, 23, 42, 0.88)',
                color: theme.colors.popYellow,
                border: '2.5px solid rgba(250, 204, 21, 0.78)',
                borderRadius: 14,
                padding: '9px 24px',
                fontSize: 22,
                fontWeight: 800,
              }}
            >
              ✦ {p}
            </div>
          ))}
        </div>
      </div>
    </AbsoluteFill>
  );
};
