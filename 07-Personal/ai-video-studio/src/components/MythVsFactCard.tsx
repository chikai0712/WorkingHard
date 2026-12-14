import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { MythVsFactData } from '../types';

interface MythVsFactCardProps {
  data: MythVsFactData;
}

export const MythVsFactCard: React.FC<MythVsFactCardProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 18, height: '100%', justifyContent: 'center' }}>
      {data.pairs.map((pair, idx) => {
        const pop = spring({
          frame: Math.max(0, frame - idx * 18),
          fps,
          config: { damping: 14, stiffness: 175 },
        });
        const accent = accentMap[pair.accent];

        return (
          <div
            key={idx}
            style={{
              opacity: Math.min(1, pop * 1.4),
              transform: `translateY(${interpolate(pop, [0, 1], [24, 0])}px)`,
              display: 'grid',
              gridTemplateColumns: '0.95fr 64px 1.25fr',
              alignItems: 'stretch',
              gap: 12,
            }}
          >
            {/* Myth */}
            <div
              style={{
                backgroundColor: '#FFF1F2',
                border: `3.5px solid ${theme.colors.border}`,
                borderRadius: theme.radius.lg,
                boxShadow: theme.shadows.cardSm,
                padding: '18px 22px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                gap: 6,
              }}
            >
              <span
                style={{
                  alignSelf: 'flex-start',
                  backgroundColor: theme.colors.danger,
                  color: '#FFFFFF',
                  fontSize: 16,
                  fontWeight: 900,
                  padding: '3px 12px',
                  borderRadius: theme.radius.pill,
                }}
              >
                ✕ 大家最擔心的事 · {pair.badge}
              </span>
              <div style={{ fontSize: 23, fontWeight: 900, color: theme.colors.ink, lineHeight: 1.3 }}>
                {pair.myth}
              </div>
            </div>

            {/* Arrow */}
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 34,
                fontWeight: 900,
                color: theme.colors.ink,
              }}
            >
              ➜
            </div>

            {/* Fact */}
            <div
              style={{
                backgroundColor: '#FFFFFF',
                border: `3.5px solid ${theme.colors.border}`,
                borderLeft: `10px solid ${accent.main}`,
                borderRadius: theme.radius.lg,
                boxShadow: theme.shadows.cardSm,
                padding: '18px 22px',
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                gap: 6,
              }}
            >
              <span
                style={{
                  alignSelf: 'flex-start',
                  backgroundColor: accent.soft,
                  color: accent.main,
                  border: `2px solid ${accent.border}`,
                  fontSize: 16,
                  fontWeight: 900,
                  padding: '3px 12px',
                  borderRadius: theme.radius.pill,
                }}
              >
                ✓ 真實機制與避坑
              </span>
              <div style={{ fontSize: 22, fontWeight: 800, color: theme.colors.ink, lineHeight: 1.35 }}>
                {pair.fact}
              </div>
            </div>
          </div>
        );
      })}
    </div>
  );
};
