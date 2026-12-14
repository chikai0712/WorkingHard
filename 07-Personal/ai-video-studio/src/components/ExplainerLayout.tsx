import React from 'react';
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import type { ChapterDef } from '../types';

interface ExplainerLayoutProps {
  channelName: string;
  episodeTag: string;
  sceneTitle: string;
  sceneSubtitle: string;
  popStamp?: string;
  chapters: ChapterDef[];
  activeChapterId: string;
  globalFrame: number;
  totalFrames: number;
  children: React.ReactNode;
}

export const ExplainerLayout: React.FC<ExplainerLayoutProps> = ({
  channelName,
  episodeTag,
  sceneTitle,
  sceneSubtitle,
  popStamp,
  chapters,
  activeChapterId,
  globalFrame,
  totalFrames,
  children,
}) => {
  const localFrame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const headerProgress = spring({
    frame: localFrame,
    fps,
    config: { damping: 14, stiffness: 170 },
  });

  const stampSpring = spring({
    frame: Math.max(0, localFrame - 12),
    fps,
    config: { damping: 10, stiffness: 200 },
  });

  const titleY = interpolate(headerProgress, [0, 1], [18, 0]);
  const titleOpacity = interpolate(localFrame, [0, 10], [0, 1], {
    extrapolateRight: 'clamp',
  });

  const overallProgress = Math.min(1, Math.max(0, globalFrame / Math.max(1, totalFrames)));

  const paletteKey = (
    activeChapterId in theme.chapterPalettes ? activeChapterId : 'news'
  ) as keyof typeof theme.chapterPalettes;
  const palette = theme.chapterPalettes[paletteKey];

  // Lively slow-drifting background geometric motion
  const driftX = Math.sin(globalFrame / 42) * 36;
  const driftY = Math.cos(globalFrame / 36) * 28;
  const spinDeg = (globalFrame * 0.35) % 360;

  return (
    <AbsoluteFill
      style={{
        background: palette.gradient,
        fontFamily: theme.fonts.sans,
        color: theme.colors.textPrimary,
        display: 'flex',
        flexDirection: 'column',
        overflow: 'hidden',
      }}
    >
      {/* Playful Floating Ambient Blobs & Geometric Accents */}
      <div
        style={{
          position: 'absolute',
          top: -120 + driftY,
          left: -90 + driftX,
          width: 460,
          height: 460,
          borderRadius: 999,
          backgroundColor: palette.blob1,
          pointerEvents: 'none',
        }}
      />
      <div
        style={{
          position: 'absolute',
          bottom: -140 - driftY,
          right: -70 - driftX,
          width: 520,
          height: 520,
          borderRadius: 999,
          backgroundColor: palette.blob2,
          pointerEvents: 'none',
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: 260 - driftY * 0.7,
          right: 220 + driftX * 0.6,
          width: 260,
          height: 260,
          borderRadius: 48,
          backgroundColor: palette.blob3,
          transform: `rotate(${spinDeg}deg)`,
          pointerEvents: 'none',
        }}
      />

      {/* Subtle Pop-Comic Dot Pattern Overlay */}
      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage: 'radial-gradient(rgba(15, 23, 42, 0.11) 1.5px, transparent 1.5px)',
          backgroundSize: '30px 30px',
          pointerEvents: 'none',
        }}
      />

      {/* Top Navigation / Channel Sticker Bar */}
      <div
        style={{
          position: 'relative',
          zIndex: 3,
          padding: '24px 60px 0 60px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              backgroundColor: theme.colors.ink,
              color: '#FFFFFF',
              padding: '6px 20px 6px 12px',
              borderRadius: theme.radius.pill,
              boxShadow: '4px 4px 0px #FACC15',
            }}
          >
            <Img
              src={staticFile('branding/logo-transparent-1024x1024.png')}
              style={{
                width: 34,
                height: 34,
                objectFit: 'contain',
              }}
            />
            <span style={{ fontSize: 20, fontWeight: 900, letterSpacing: 0.6 }}>
              {channelName}
            </span>
          </div>

          <span
            style={{
              fontSize: 18,
              fontWeight: 800,
              color: theme.colors.ink,
              backgroundColor: theme.colors.popYellow,
              border: `2.5px solid ${theme.colors.ink}`,
              boxShadow: '3px 3px 0px #0F172A',
              padding: '6px 16px',
              borderRadius: theme.radius.pill,
              transform: 'rotate(-1.2deg)',
            }}
          >
            {episodeTag}
          </span>
        </div>

        {/* Vibrant Chapter Pills */}
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          {chapters.map((ch) => {
            const isActive = ch.id === activeChapterId;
            return (
              <div
                key={ch.id}
                style={{
                  fontSize: 17,
                  fontWeight: 800,
                  padding: '7px 17px',
                  borderRadius: theme.radius.pill,
                  backgroundColor: isActive ? palette.accent : 'rgba(255,255,255,0.88)',
                  color: isActive ? '#FFFFFF' : theme.colors.textSecondary,
                  border: `2.5px solid ${theme.colors.ink}`,
                  boxShadow: isActive ? '4px 4px 0px #0F172A' : 'none',
                  transform: isActive ? 'translateY(-2px)' : 'none',
                }}
              >
                {ch.label}
              </div>
            );
          })}
        </div>
      </div>

      {/* Scene Title & Subtitle + Optional Exaggerated Pop Stamp */}
      <div
        style={{
          position: 'relative',
          zIndex: 3,
          padding: '20px 60px 10px 60px',
          display: 'flex',
          alignItems: 'flex-start',
          justifyContent: 'space-between',
          gap: 24,
          transform: `translateY(${titleY}px)`,
          opacity: titleOpacity,
        }}
      >
        <div style={{ flex: 1 }}>
          <h1
            style={{
              margin: 0,
              fontSize: 44,
              fontWeight: 900,
              letterSpacing: -0.5,
              lineHeight: 1.2,
              color: theme.colors.ink,
            }}
          >
            {sceneTitle}
          </h1>
          <p
            style={{
              margin: '8px 0 0 0',
              fontSize: 23,
              fontWeight: 700,
              color: theme.colors.textSecondary,
              lineHeight: 1.4,
            }}
          >
            {sceneSubtitle}
          </p>
        </div>

        {popStamp && (
          <div
            style={{
              flexShrink: 0,
              transform: `scale(${interpolate(stampSpring, [0, 1], [1.8, 1])}) rotate(3.5deg)`,
              opacity: stampSpring,
              backgroundColor: theme.colors.danger,
              color: '#FFFFFF',
              border: `3.5px solid ${theme.colors.ink}`,
              boxShadow: '6px 6px 0px #0F172A',
              borderRadius: theme.radius.lg,
              padding: '10px 24px',
              fontSize: 25,
              fontWeight: 900,
              letterSpacing: 0.5,
            }}
          >
            {popStamp}
          </div>
        )}
      </div>

      {/* Main Content Stage */}
      <div
        style={{
          position: 'relative',
          zIndex: 2,
          flex: 1,
          padding: '10px 60px 148px 60px',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
        }}
      >
        {children}
      </div>

      {/* Bottom Colorful Progress Bar */}
      <div
        style={{
          position: 'absolute',
          bottom: 0,
          left: 0,
          right: 0,
          height: 12,
          backgroundColor: 'rgba(15, 23, 42, 0.16)',
          zIndex: 10,
        }}
      >
        <div
          style={{
            height: '100%',
            width: `${overallProgress * 100}%`,
            background: `linear-gradient(90deg, ${theme.colors.primary}, ${palette.accent}, ${theme.colors.popYellow})`,
          }}
        />
      </div>
    </AbsoluteFill>
  );
};
