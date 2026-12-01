import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import type { ChecklistData } from '../types';

export const ChecklistCard: React.FC<{ data: ChecklistData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 24 }}>
      {data.items.map((item, idx) => {
        const delay = idx * 36;
        const p = spring({
          frame: Math.max(0, frame - delay),
          fps,
          config: { damping: 16, stiffness: 130 },
        });
        const checkDone = frame > delay + 22;

        return (
          <div
            key={item.tag}
            style={{
              opacity: p,
              transform: `translateY(${interpolate(p, [0, 1], [24, 0])}px)`,
              backgroundColor: theme.colors.bgSurface,
              borderRadius: theme.radius.xl,
              border: `1.5px solid ${checkDone ? theme.colors.primaryBorder : theme.colors.border}`,
              boxShadow: theme.shadows.card,
              padding: '28px 34px',
              display: 'flex',
              alignItems: 'center',
              gap: 28,
            }}
          >
            <div
              style={{
                width: 68,
                height: 68,
                borderRadius: 18,
                flexShrink: 0,
                backgroundColor: checkDone ? theme.colors.danger : theme.colors.dangerSoft,
                color: checkDone ? '#FFFFFF' : theme.colors.danger,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 32,
                fontWeight: 900,
              }}
            >
              !
            </div>

            <div style={{ flex: 1, display: 'flex', flexDirection: 'column', gap: 8 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                <span
                  style={{
                    fontFamily: theme.fonts.mono,
                    fontSize: 17,
                    fontWeight: 800,
                    color: theme.colors.danger,
                    backgroundColor: theme.colors.dangerSoft,
                    border: `1px solid ${theme.colors.dangerBorder}`,
                    padding: '4px 12px',
                    borderRadius: theme.radius.pill,
                  }}
                >
                  {item.tag}
                </span>
                <h3 style={{ margin: 0, fontSize: 30, fontWeight: 800, color: theme.colors.textPrimary }}>
                  {item.title}
                </h3>
              </div>
              <p style={{ margin: 0, fontSize: 22, fontWeight: 500, color: theme.colors.textSecondary, lineHeight: 1.5 }}>
                {item.detail}
              </p>
            </div>
          </div>
        );
      })}
    </div>
  );
};
