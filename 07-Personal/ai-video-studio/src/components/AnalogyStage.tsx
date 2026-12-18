import React from 'react';
import {
  Audio,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { accentMap, theme } from '../theme';
import type { AnalogyStageData } from '../types';

interface AnalogyStageProps {
  data: AnalogyStageData;
  sceneFrames?: number;
}

const CLOUD_TASKS = [
  { icon: '🌐', text: '雲端瀏覽器開網頁中...', startRatio: 0.14, top: '17%', left: '5%', accent: '#2563EB' },
  { icon: '✈️', text: '跨站比價航班 & 電商...', startRatio: 0.34, top: '34%', right: '5%', accent: '#EA580C' },
  { icon: '🔔', text: '找到低價！推播通知你', startRatio: 0.68, top: '54%', left: '6%', accent: '#059669' },
];

export const AnalogyStage: React.FC<AnalogyStageProps> = ({ data, sceneFrames = 900 }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const imgScale = interpolate(frame, [0, sceneFrames], [1.0, 1.09], {
    extrapolateRight: 'clamp',
  });
  const imgPanX = interpolate(frame, [0, sceneFrames], [0, -16], {
    extrapolateRight: 'clamp',
  });
  const floatY = Math.sin(frame * 0.065) * 6;

  const stagePop = spring({ frame, fps, config: { damping: 14, stiffness: 165 } });

  // Active right-side card spotlight synced to narration timeline
  const rowCount = Math.max(1, data.mappingRows.length);
  const activeRowIdx = Math.min(rowCount - 1, Math.floor((frame / Math.max(1, sceneFrames)) * rowCount));

  const floatingTasks = data.floatingPills ?? CLOUD_TASKS;
  const badgeSuffix = data.badgeSuffix !== undefined ? data.badgeSuffix : ' · 雲端運作中';
  const hudBadge =
    data.hudBadge !== undefined
      ? data.hudBadge
      : { title: '🌙 手機放口袋休眠中', subtitle: '🔋 電量 100% · 📶 流量 0 MB' };

  // Phone battery zero-drain HUD appears in second half (~19s)
  const phoneHudStart = Math.round(sceneFrames * 0.54);
  const phoneHudPop =
    frame >= phoneHudStart
      ? spring({ frame: frame - phoneHudStart, fps, config: { damping: 11, stiffness: 210 } })
      : 0;

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18, height: '100%' }}>
      {floatingTasks.map((t, idx) => (
        <Sequence key={`cloud-sfx-${idx}`} from={Math.round(sceneFrames * t.startRatio)} durationInFrames={14}>
          <Audio src={staticFile('sfx/pop.mp3')} volume={0.22} />
        </Sequence>
      ))}
      {hudBadge && (
        <Sequence from={phoneHudStart} durationInFrames={22}>
          <Audio src={staticFile('sfx/ding.mp3')} volume={0.26} />
        </Sequence>
      )}

      <div style={{ display: 'grid', gridTemplateColumns: '1.15fr 1fr', gap: 24, flex: 1 }}>
        {/* Left: Animated 3D Analogy Mini-Clip Stage */}
        <div
          style={{
            transform: `scale(${interpolate(stagePop, [0, 1], [0.95, 1])})`,
            backgroundColor: '#0F172A',
            border: `4px solid ${theme.colors.border}`,
            borderRadius: theme.radius.xl,
            boxShadow: theme.shadows.card,
            overflow: 'hidden',
            position: 'relative',
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          {data.imagePath ? (
            <Img
              src={staticFile(data.imagePath)}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                transform: `scale(${imgScale}) translate(${imgPanX}px, ${floatY}px)`,
              }}
            />
          ) : (
            <div
              style={{
                flex: 1,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: '#FFFFFF',
                fontSize: 32,
                fontWeight: 900,
              }}
            >
              {data.analogyTitle}
            </div>
          )}

          {/* Top-left live badge */}
          <div
            style={{
              position: 'absolute',
              top: 16,
              left: 16,
              backgroundColor: theme.colors.popYellow,
              color: theme.colors.ink,
              border: `3px solid ${theme.colors.border}`,
              borderRadius: theme.radius.pill,
              padding: '6px 18px',
              fontSize: 19,
              fontWeight: 900,
              boxShadow: theme.shadows.cardSm,
              display: 'flex',
              alignItems: 'center',
              gap: 8,
            }}
          >
            <span
              style={{
                width: 10,
                height: 10,
                borderRadius: 999,
                backgroundColor: '#059669',
                opacity: 0.55 + Math.sin(frame * 0.25) * 0.45,
              }}
            />
            {data.badge}
            {badgeSuffix}
          </div>

          {/* Orbiting Floating Task Pills */}
          {floatingTasks.map((t, idx) => {
            const startF = Math.round(sceneFrames * t.startRatio);
            if (frame < startF) return null;
            const pop = spring({ frame: frame - startF, fps, config: { damping: 11, stiffness: 220 } });
            const bobY = Math.sin((frame - startF) * 0.1 + idx * 1.7) * 5;
            return (
              <div
                key={idx}
                style={{
                  position: 'absolute',
                  top: t.top,
                  ...(t.left ? { left: t.left } : { right: t.right }),
                  opacity: Math.min(1, pop * 1.4),
                  transform: `translateY(${interpolate(pop, [0, 1], [18, 0]) + bobY}px) scale(${interpolate(pop, [0, 1], [0.82, 1])})`,
                  backgroundColor: 'rgba(15, 23, 42, 0.92)',
                  color: '#FFFFFF',
                  border: `3px solid ${t.accent}`,
                  borderRadius: 16,
                  padding: '8px 16px',
                  fontSize: 18,
                  fontWeight: 900,
                  boxShadow: '4px 5px 0px rgba(0,0,0,0.45)',
                  display: 'flex',
                  alignItems: 'center',
                  gap: 8,
                }}
              >
                <span style={{ fontSize: 22 }}>{t.icon}</span>
                <span>{t.text}</span>
              </div>
            );
          })}

          {/* Animated Status HUD */}
          {hudBadge && frame >= phoneHudStart && (
            <div
              style={{
                position: 'absolute',
                top: 16,
                right: 16,
                opacity: Math.min(1, phoneHudPop * 1.4),
                transform: `scale(${interpolate(phoneHudPop, [0, 1], [0.75, 1])})`,
                backgroundColor: 'rgba(6, 78, 59, 0.95)',
                color: '#FFFFFF',
                border: '3px solid #34D399',
                borderRadius: 18,
                padding: '10px 16px',
                boxShadow: '5px 5px 0px rgba(0,0,0,0.45)',
                display: 'flex',
                flexDirection: 'column',
                gap: 4,
              }}
            >
              <div style={{ fontSize: 15, fontWeight: 900, color: '#6EE7B7' }}>
                {hudBadge.title}
              </div>
              <div style={{ fontSize: 18, fontWeight: 900 }}>
                {hudBadge.subtitle}
              </div>
            </div>
          )}

          {/* Bottom Caption Overlay */}
          <div
            style={{
              position: 'absolute',
              bottom: 0,
              left: 0,
              right: 0,
              background: 'linear-gradient(180deg, rgba(15,23,42,0) 0%, rgba(15,23,42,0.92) 45%)',
              padding: '28px 22px 18px',
              color: '#FFFFFF',
            }}
          >
            <div style={{ fontSize: 28, fontWeight: 900, marginBottom: 4 }}>{data.analogyTitle}</div>
            <div style={{ fontSize: 19, fontWeight: 600, color: '#E2E8F0' }}>{data.analogyDesc}</div>
          </div>
        </div>

        {/* Right: 1-to-1 Layman Translation Cards with Active Spotlight */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14, justifyContent: 'center' }}>
          {data.mappingRows.map((row, idx) => {
            const rowPop = spring({
              frame: Math.max(0, frame - idx * 14 - 8),
              fps,
              config: { damping: 14, stiffness: 180 },
            });
            const accent = accentMap[row.accent];
            const isActive = idx === activeRowIdx && frame > 25;
            const pulse = isActive ? 1.02 + Math.sin(frame * 0.12) * 0.008 : 1;
            return (
              <div
                key={idx}
                style={{
                  opacity: Math.min(1, rowPop * 1.4),
                  transform: `translateX(${interpolate(rowPop, [0, 1], [32, 0])}px) scale(${pulse})`,
                  backgroundColor: isActive ? accent.soft : '#FFFFFF',
                  border: `3.5px solid ${isActive ? accent.main : theme.colors.border}`,
                  borderRadius: theme.radius.lg,
                  boxShadow: isActive
                    ? `0 0 0 3px ${accent.main}33, ${theme.shadows.cardSm}`
                    : theme.shadows.cardSm,
                  padding: '16px 20px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 8,
                }}
              >
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 10 }}>
                  <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                    <span
                      style={{
                        backgroundColor: isActive ? accent.main : accent.soft,
                        color: isActive ? '#FFFFFF' : accent.main,
                        border: `2px solid ${accent.border}`,
                        borderRadius: theme.radius.pill,
                        padding: '4px 14px',
                        fontSize: 18,
                        fontWeight: 900,
                      }}
                    >
                      {row.aiConcept}
                    </span>
                    <span style={{ fontSize: 22, fontWeight: 900, color: theme.colors.textMuted }}>＝</span>
                  </div>
                  {isActive && (
                    <span
                      style={{
                        backgroundColor: accent.main,
                        color: '#FFFFFF',
                        fontSize: 13,
                        fontWeight: 900,
                        padding: '2px 10px',
                        borderRadius: 999,
                      }}
                    >
                      ▶ 原理重點
                    </span>
                  )}
                </div>
                <div style={{ fontSize: 23, fontWeight: 900, color: theme.colors.ink, lineHeight: 1.3 }}>
                  {row.everydayRole}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Bottom Takeaway */}
      <div
        style={{
          backgroundColor: theme.colors.ink,
          color: '#FFFFFF',
          border: `3.5px solid ${theme.colors.popYellow}`,
          borderRadius: theme.radius.lg,
          padding: '12px 24px',
          fontSize: 22,
          fontWeight: 800,
          textAlign: 'center',
          boxShadow: theme.shadows.cardSm,
        }}
      >
        💡 {data.bottomTakeaway}
      </div>
    </div>
  );
};
