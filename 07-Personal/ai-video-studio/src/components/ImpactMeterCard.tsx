import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { ImpactMeterData } from '../types';

interface ImpactMeterCardProps {
  data: ImpactMeterData;
}

export const ImpactMeterCard: React.FC<ImpactMeterCardProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const verdictPop = spring({
    frame: Math.max(0, frame - 34),
    fps,
    config: { damping: 14, stiffness: 180 },
  });

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 20, height: '100%', justifyContent: 'space-between' }}>
      <div style={{ display: 'flex', flexDirection: 'column', gap: 18, flex: 1, justifyContent: 'center' }}>
        {data.meters.map((m, idx) => {
          const barSpring = spring({
            frame: Math.max(0, frame - idx * 12),
            fps,
            config: { damping: 15, stiffness: 140 },
          });
          const accent = accentMap[m.accent];
          const fillPct = Math.max(0, Math.min(100, m.score)) * barSpring;

          return (
            <div
              key={idx}
              style={{
                backgroundColor: '#FFFFFF',
                border: `4px solid ${theme.colors.border}`,
                borderRadius: theme.radius.xl,
                boxShadow: theme.shadows.cardSm,
                padding: '20px 26px',
                display: 'flex',
                flexDirection: 'column',
                gap: 10,
              }}
            >
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
                <div style={{ fontSize: 26, fontWeight: 900, color: theme.colors.ink }}>{m.label}</div>
                <div
                  style={{
                    backgroundColor: accent.soft,
                    color: accent.main,
                    border: `2.5px solid ${accent.border}`,
                    borderRadius: theme.radius.pill,
                    padding: '4px 16px',
                    fontSize: 22,
                    fontWeight: 900,
                  }}
                >
                  {m.scoreText}
                </div>
              </div>

              <div
                style={{
                  width: '100%',
                  height: 22,
                  backgroundColor: '#E2E8F0',
                  border: `2.5px solid ${theme.colors.border}`,
                  borderRadius: theme.radius.pill,
                  overflow: 'hidden',
                }}
              >
                <div
                  style={{
                    width: `${fillPct}%`,
                    height: '100%',
                    backgroundColor: accent.main,
                    borderRadius: theme.radius.pill,
                  }}
                />
              </div>

              <div style={{ fontSize: 20, fontWeight: 600, color: theme.colors.textSecondary }}>{m.detail}</div>
            </div>
          );
        })}
      </div>

      {/* Verdict Strip */}
      <div
        style={{
          opacity: Math.min(1, verdictPop * 1.4),
          transform: `translateY(${interpolate(verdictPop, [0, 1], [16, 0])}px)`,
          backgroundColor: theme.colors.popYellow,
          border: `4px solid ${theme.colors.border}`,
          borderRadius: theme.radius.lg,
          boxShadow: theme.shadows.cardSm,
          padding: '15px 24px',
          display: 'flex',
          alignItems: 'center',
          gap: 16,
        }}
      >
        <span
          style={{
            backgroundColor: theme.colors.ink,
            color: theme.colors.popYellow,
            borderRadius: theme.radius.pill,
            padding: '6px 18px',
            fontSize: 19,
            fontWeight: 900,
            whiteSpace: 'nowrap',
          }}
        >
          {data.verdictBadge}
        </span>
        <span style={{ fontSize: 22, fontWeight: 900, color: theme.colors.ink }}>{data.verdictText}</span>
      </div>
    </div>
  );
};
