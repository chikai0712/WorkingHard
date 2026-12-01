import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { KeyMetricsData } from '../types';

export const KeyMetricsCard: React.FC<{ data: KeyMetricsData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: 'repeat(3, 1fr)',
        gap: 32,
        alignItems: 'stretch',
      }}
    >
      {data.cards.map((card, idx) => {
        const delay = idx * 18;
        const progress = spring({
          frame: Math.max(0, frame - delay),
          fps,
          config: { damping: 16, stiffness: 130 },
        });
        const colors = accentMap[card.accent];

        return (
          <div
            key={card.badge}
            style={{
              opacity: progress,
              transform: `translateY(${interpolate(progress, [0, 1], [36, 0])}px)`,
              backgroundColor: theme.colors.bgSurface,
              borderRadius: theme.radius.xl,
              border: `1.5px solid ${theme.colors.border}`,
              borderTop: `8px solid ${colors.main}`,
              boxShadow: theme.shadows.card,
              padding: '36px 34px',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
              gap: 24,
              minHeight: 480,
            }}
          >
            <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
              <span
                style={{
                  alignSelf: 'flex-start',
                  fontSize: 19,
                  fontWeight: 700,
                  color: colors.main,
                  backgroundColor: colors.soft,
                  border: `1px solid ${colors.border}`,
                  padding: '6px 16px',
                  borderRadius: theme.radius.pill,
                }}
              >
                {card.badge}
              </span>

              <div
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 28,
                  fontWeight: 800,
                  color: colors.main,
                  letterSpacing: -0.4,
                }}
              >
                {card.metric}
              </div>

              <h2
                style={{
                  margin: 0,
                  fontSize: 36,
                  fontWeight: 800,
                  color: theme.colors.textPrimary,
                  lineHeight: 1.25,
                }}
              >
                {card.heading}
              </h2>
            </div>

            <p
              style={{
                margin: 0,
                fontSize: 24,
                fontWeight: 500,
                color: theme.colors.textSecondary,
                lineHeight: 1.6,
              }}
            >
              {card.description}
            </p>
          </div>
        );
      })}
    </div>
  );
};
