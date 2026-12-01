import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import type { NewsAlertData } from '../types';

export const NewsAlertCard: React.FC<{ data: NewsAlertData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 140 },
  });

  const gaugeProgress = interpolate(frame, [10, 55], [0, 0.92], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const timelineWidth = interpolate(frame, [28, 75], [0, 100], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const circumference = 2 * Math.PI * 86;
  const strokeDashoffset = circumference * (1 - gaugeProgress);

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: '1.35fr 0.65fr',
        gap: 32,
        alignItems: 'stretch',
        transform: `translateY(${interpolate(cardIn, [0, 1], [28, 0])}px)`,
        opacity: cardIn,
      }}
    >
      {/* Left: Main Alert + CVEs + Timeline */}
      <div
        style={{
          backgroundColor: theme.colors.bgSurface,
          borderRadius: theme.radius.xl,
          border: `3px solid ${theme.colors.ink}`,
          boxShadow: theme.shadows.card,
          padding: 40,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          gap: 28,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <span
            style={{
              backgroundColor: theme.colors.danger,
              color: '#FFFFFF',
              fontSize: 20,
              fontWeight: 800,
              padding: '8px 20px',
              borderRadius: theme.radius.pill,
              letterSpacing: 1,
            }}
          >
            {data.severity} ALERT
          </span>
          <span
            style={{
              fontSize: 21,
              fontWeight: 600,
              color: theme.colors.textSecondary,
            }}
          >
            {data.date}
          </span>
        </div>

        {/* CVE Badges */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          {data.cves.map((cve, idx) => {
            const itemIn = spring({
              frame: Math.max(0, frame - 14 - idx * 12),
              fps,
              config: { damping: 18, stiffness: 160 },
            });
            return (
              <div
                key={cve.id}
                style={{
                  opacity: itemIn,
                  transform: `translateX(${interpolate(itemIn, [0, 1], [-24, 0])}px)`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  backgroundColor: theme.colors.dangerSoft,
                  border: `1.5px solid ${theme.colors.dangerBorder}`,
                  borderRadius: theme.radius.md,
                  padding: '20px 26px',
                }}
              >
                <span
                  style={{
                    fontFamily: theme.fonts.mono,
                    fontSize: 30,
                    fontWeight: 800,
                    color: theme.colors.danger,
                  }}
                >
                  {cve.id}
                </span>
                <span
                  style={{
                    fontSize: 24,
                    fontWeight: 700,
                    color: theme.colors.textPrimary,
                  }}
                >
                  {cve.label}
                </span>
              </div>
            );
          })}
        </div>

        {/* Affected Version Timeline */}
        <div
          style={{
            backgroundColor: theme.colors.bgSubtle,
            borderRadius: theme.radius.md,
            padding: '22px 26px',
            border: `1px solid ${theme.colors.border}`,
          }}
        >
          <div
            style={{
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              marginBottom: 14,
            }}
          >
            <span
              style={{
                fontSize: 20,
                fontWeight: 700,
                color: theme.colors.textSecondary,
              }}
            >
              受影響核心版本跨度（橫跨超過 10 年）
            </span>
            <span
              style={{
                fontFamily: theme.fonts.mono,
                fontSize: 22,
                fontWeight: 800,
                color: theme.colors.danger,
              }}
            >
              {data.affectedRange}
            </span>
          </div>
          <div
            style={{
              height: 16,
              backgroundColor: '#E2E8F0',
              borderRadius: theme.radius.pill,
              overflow: 'hidden',
            }}
          >
            <div
              style={{
                height: '100%',
                width: `${timelineWidth}%`,
                background: 'linear-gradient(90deg, #F59E0B 0%, #DC2626 100%)',
                borderRadius: theme.radius.pill,
              }}
            />
          </div>
        </div>
      </div>

      {/* Right: CVSS Score Gauge + Global Impact */}
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: 28,
        }}
      >
        <div
          style={{
            flex: 1,
            backgroundColor: theme.colors.bgSurface,
            borderRadius: theme.radius.xl,
            border: `3px solid ${theme.colors.ink}`,
            boxShadow: theme.shadows.card,
            padding: 32,
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'center',
            justifyContent: 'center',
          }}
        >
          <div style={{ position: 'relative', width: 210, height: 210 }}>
            <svg width="210" height="210" viewBox="0 0 210 210">
              <circle
                cx="105"
                cy="105"
                r="86"
                fill="none"
                stroke="#F1F5F9"
                strokeWidth="18"
              />
              <circle
                cx="105"
                cy="105"
                r="86"
                fill="none"
                stroke={theme.colors.danger}
                strokeWidth="18"
                strokeLinecap="round"
                strokeDasharray={circumference}
                strokeDashoffset={strokeDashoffset}
                transform="rotate(-90 105 105)"
              />
            </svg>
            <div
              style={{
                position: 'absolute',
                inset: 0,
                display: 'flex',
                flexDirection: 'column',
                alignItems: 'center',
                justifyContent: 'center',
              }}
            >
              <span
                style={{
                  fontSize: 18,
                  fontWeight: 700,
                  color: theme.colors.textMuted,
                  letterSpacing: 1.5,
                }}
              >
                CVSS v4.0
              </span>
              <span
                style={{
                  fontSize: 64,
                  fontWeight: 900,
                  color: theme.colors.danger,
                  lineHeight: 1.05,
                }}
              >
                {data.cvss}
              </span>
              <span
                style={{
                  fontSize: 18,
                  fontWeight: 700,
                  color: theme.colors.danger,
                }}
              >
                CRITICAL
              </span>
            </div>
          </div>
        </div>

        <div
          style={{
            backgroundColor: theme.colors.popYellow,
            borderRadius: theme.radius.xl,
            border: `3px solid ${theme.colors.ink}`,
            boxShadow: theme.shadows.card,
            padding: '28px 32px',
            display: 'flex',
            flexDirection: 'column',
            gap: 8,
          }}
        >
          <span
            style={{
              fontSize: 54,
              fontWeight: 900,
              color: theme.colors.primary,
              lineHeight: 1,
            }}
          >
            {data.impactStat}
          </span>
          <span
            style={{
              fontSize: 21,
              fontWeight: 600,
              color: theme.colors.textPrimary,
              lineHeight: 1.45,
            }}
          >
            {data.impactLabel}
          </span>
        </div>
      </div>
    </div>
  );
};
