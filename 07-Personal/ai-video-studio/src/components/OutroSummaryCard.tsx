import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import type { OutroData } from '../types';

export const OutroSummaryCard: React.FC<{ data: OutroData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const ctaIn = spring({
    frame: Math.max(0, frame - 65),
    fps,
    config: { damping: 18, stiffness: 140 },
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 28 }}>
      <div
        style={{
          backgroundColor: theme.colors.bgSurface,
          borderRadius: theme.radius.xl,
          border: `3px solid ${theme.colors.ink}`,
          boxShadow: theme.shadows.card,
          padding: '38px 44px',
          display: 'flex',
          flexDirection: 'column',
          gap: 24,
        }}
      >
        {data.actions.map((action, idx) => {
          const p = spring({
            frame: Math.max(0, frame - idx * 18),
            fps,
            config: { damping: 16, stiffness: 140 },
          });
          return (
            <div
              key={action}
              style={{
                opacity: p,
                transform: `translateX(${interpolate(p, [0, 1], [-24, 0])}px)`,
                display: 'flex',
                alignItems: 'center',
                gap: 22,
              }}
            >
              <div
                style={{
                  width: 52,
                  height: 52,
                  borderRadius: 999,
                  backgroundColor: theme.colors.success,
                  color: '#FFFFFF',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 26,
                  fontWeight: 900,
                  flexShrink: 0,
                }}
              >
                ✓
              </div>
              <span
                style={{
                  fontSize: 32,
                  fontWeight: 800,
                  color: theme.colors.textPrimary,
                }}
              >
                {action}
              </span>
            </div>
          );
        })}
      </div>

      <div
        style={{
          opacity: ctaIn,
          transform: `translateY(${interpolate(ctaIn, [0, 1], [16, 0])}px)`,
          backgroundColor: theme.colors.primary,
          color: '#FFFFFF',
          borderRadius: theme.radius.xl,
          padding: '26px 40px',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          boxShadow: theme.shadows.floating,
        }}
      >
        <span style={{ fontSize: 28, fontWeight: 800 }}>{data.cta}</span>
        <span
          style={{
            backgroundColor: '#FFFFFF',
            color: theme.colors.primary,
            fontSize: 22,
            fontWeight: 900,
            padding: '10px 26px',
            borderRadius: theme.radius.pill,
          }}
        >
          訂閱 + 開啟小鈴鐺
        </span>
      </div>
    </div>
  );
};
