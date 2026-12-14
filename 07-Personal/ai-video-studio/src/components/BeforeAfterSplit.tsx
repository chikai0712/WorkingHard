import React from 'react';
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import type { BeforeAfterSplitData } from '../types';

interface BeforeAfterSplitProps {
  data: BeforeAfterSplitData;
}

export const BeforeAfterSplit: React.FC<BeforeAfterSplitProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const leftPop = spring({ frame, fps, config: { damping: 14, stiffness: 170 } });
  const rightPop = spring({
    frame: Math.max(0, frame - 14),
    fps,
    config: { damping: 13, stiffness: 175 },
  });
  const verdictPop = spring({
    frame: Math.max(0, frame - 28),
    fps,
    config: { damping: 14, stiffness: 180 },
  });

  const leftX = interpolate(leftPop, [0, 1], [-40, 0]);
  const rightX = interpolate(rightPop, [0, 1], [40, 0]);
  const kenBurnsScale = interpolate(frame, [0, 300], [1.0, 1.07], {
    extrapolateRight: 'clamp',
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 16, height: '100%' }}>
      <div style={{ display: 'grid', gridTemplateColumns: data.imagePath ? '0.88fr 0.88fr 1.24fr' : '1fr 1fr', gap: 20, flex: 1 }}>
        {/* BEFORE Card */}
        <div
          style={{
            transform: `translateX(${leftX}px)`,
            opacity: Math.min(1, leftPop * 1.4),
            backgroundColor: '#FFF1F2',
            border: `4px solid ${theme.colors.border}`,
            borderRadius: theme.radius.xl,
            boxShadow: theme.shadows.card,
            padding: '22px 22px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
              <span
                style={{
                  backgroundColor: theme.colors.danger,
                  color: '#FFFFFF',
                  fontSize: 18,
                  fontWeight: 900,
                  padding: '5px 14px',
                  borderRadius: theme.radius.pill,
                  border: `2.5px solid ${theme.colors.border}`,
                }}
              >
                {data.beforeLabel}
              </span>
              <span style={{ fontSize: 20, fontWeight: 900, color: theme.colors.danger }}>
                {data.beforeMetric}
              </span>
            </div>
            <div style={{ fontSize: 27, fontWeight: 900, color: theme.colors.ink, marginBottom: 14, lineHeight: 1.25 }}>
              {data.beforeHeadline}
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {data.beforeBullets.map((b, i) => (
                <div
                  key={i}
                  style={{
                    backgroundColor: '#FFFFFF',
                    border: `2.5px solid ${theme.colors.border}`,
                    borderRadius: theme.radius.md,
                    padding: '10px 14px',
                    fontSize: 19,
                    fontWeight: 700,
                    color: theme.colors.textPrimary,
                    display: 'flex',
                    alignItems: 'center',
                    gap: 10,
                    lineHeight: 1.35,
                  }}
                >
                  <span style={{ color: theme.colors.danger, fontWeight: 900 }}>✕</span>
                  <span>{b}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* AFTER Card */}
        <div
          style={{
            transform: `translateX(${rightX}px)`,
            opacity: Math.min(1, rightPop * 1.4),
            backgroundColor: '#ECFDF5',
            border: `4px solid ${theme.colors.border}`,
            borderRadius: theme.radius.xl,
            boxShadow: theme.shadows.card,
            padding: '22px 22px',
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <div>
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
              <span
                style={{
                  backgroundColor: theme.colors.success,
                  color: '#FFFFFF',
                  fontSize: 18,
                  fontWeight: 900,
                  padding: '5px 14px',
                  borderRadius: theme.radius.pill,
                  border: `2.5px solid ${theme.colors.border}`,
                }}
              >
                {data.afterLabel}
              </span>
              <span style={{ fontSize: 20, fontWeight: 900, color: theme.colors.success }}>
                {data.afterMetric}
              </span>
            </div>
            <div style={{ fontSize: 27, fontWeight: 900, color: theme.colors.ink, marginBottom: 14, lineHeight: 1.25 }}>
              {data.afterHeadline}
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
              {data.afterBullets.map((b, i) => (
                <div
                  key={i}
                  style={{
                    backgroundColor: '#FFFFFF',
                    border: `2.5px solid ${theme.colors.border}`,
                    borderRadius: theme.radius.md,
                    padding: '10px 14px',
                    fontSize: 19,
                    fontWeight: 700,
                    color: theme.colors.textPrimary,
                    display: 'flex',
                    alignItems: 'center',
                    gap: 10,
                    lineHeight: 1.35,
                  }}
                >
                  <span style={{ color: theme.colors.success, fontWeight: 900 }}>✓</span>
                  <span>{b}</span>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Optional Visual Hero Illustration (preserved 16:9 aspect ratio — zero character cropping) */}
        {data.imagePath && (
          <div
            style={{
              opacity: Math.min(1, rightPop * 1.4),
              border: `4px solid ${theme.colors.border}`,
              borderRadius: theme.radius.xl,
              boxShadow: theme.shadows.card,
              overflow: 'hidden',
              backgroundColor: '#0F172A',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}
          >
            <div style={{ width: '100%', aspectRatio: '16 / 9', overflow: 'hidden', position: 'relative' }}>
              <Img
                src={staticFile(data.imagePath)}
                style={{
                  width: '100%',
                  height: '100%',
                  objectFit: 'cover',
                  objectPosition: 'center',
                  transform: `scale(${kenBurnsScale})`,
                }}
              />
            </div>
            <div
              style={{
                flex: 1,
                backgroundColor: '#0F172A',
                color: '#FFFFFF',
                padding: '16px 20px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                gap: 6,
                borderTop: `3px solid ${theme.colors.popYellow}`,
              }}
            >
              <div style={{ fontSize: 17, fontWeight: 900, color: theme.colors.popYellow }}>
                ⚡ 背景執行新時代
              </div>
              <div style={{ fontSize: 20, fontWeight: 800, color: '#F8FAFC', lineHeight: 1.35 }}>
                手機放下休息，雲端小幫手照樣幫你比價、查機票與找餐廳！
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Bottom Verdict Strip */}
      <div
        style={{
          opacity: Math.min(1, verdictPop * 1.4),
          transform: `translateY(${interpolate(verdictPop, [0, 1], [14, 0])}px)`,
          backgroundColor: theme.colors.popYellow,
          border: `3.5px solid ${theme.colors.border}`,
          borderRadius: theme.radius.lg,
          boxShadow: theme.shadows.cardSm,
          padding: '13px 24px',
          fontSize: 23,
          fontWeight: 900,
          color: theme.colors.ink,
          textAlign: 'center',
        }}
      >
        {data.bottomVerdict}
      </div>
    </div>
  );
};
