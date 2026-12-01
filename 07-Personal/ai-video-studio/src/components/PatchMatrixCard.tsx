import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import type { PatchMatrixData } from '../types';

export const PatchMatrixCard: React.FC<{ data: PatchMatrixData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: 32,
        alignItems: 'stretch',
      }}
    >
      {/* Left: Official Patched Versions */}
      <div
        style={{
          backgroundColor: theme.colors.bgSurface,
          borderRadius: theme.radius.xl,
          border: `3px solid ${theme.colors.ink}`,
          boxShadow: theme.shadows.card,
          padding: 36,
          display: 'flex',
          flexDirection: 'column',
          gap: 20,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <h2 style={{ margin: 0, fontSize: 30, fontWeight: 800, color: theme.colors.textPrimary }}>
            換新版廚房手冊（徹底根治）
          </h2>
          <span
            style={{
              backgroundColor: theme.colors.successSoft,
              color: theme.colors.success,
              border: `1px solid ${theme.colors.successBorder}`,
              fontSize: 17,
              fontWeight: 800,
              padding: '6px 14px',
              borderRadius: theme.radius.pill,
            }}
          >
            最推薦
          </span>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 16 }}>
          {data.patches.map((row, idx) => {
            const p = spring({
              frame: Math.max(0, frame - idx * 12),
              fps,
              config: { damping: 18, stiffness: 150 },
            });
            return (
              <div
                key={row.branch}
                style={{
                  opacity: p,
                  transform: `translateX(${interpolate(p, [0, 1], [-20, 0])}px)`,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'space-between',
                  backgroundColor: theme.colors.successSoft,
                  border: `1.5px solid ${theme.colors.successBorder}`,
                  borderRadius: theme.radius.md,
                  padding: '18px 24px',
                }}
              >
                <div>
                  <div style={{ fontSize: 26, fontWeight: 800, color: theme.colors.textPrimary }}>
                    {row.branch}
                  </div>
                  <div style={{ fontSize: 16, fontWeight: 600, color: theme.colors.textMuted }}>
                    {row.status}
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                  <span style={{ fontSize: 22, color: theme.colors.textMuted }}>→</span>
                  <span
                    style={{
                      fontFamily: theme.fonts.mono,
                      fontSize: 30,
                      fontWeight: 900,
                      color: theme.colors.success,
                      backgroundColor: '#FFFFFF',
                      padding: '8px 18px',
                      borderRadius: 10,
                      border: `1.5px solid ${theme.colors.success}`,
                    }}
                  >
                    {row.fixed}
                  </span>
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Right: Temporary Workarounds */}
      <div
        style={{
          backgroundColor: theme.colors.bgSurface,
          borderRadius: theme.radius.xl,
          border: `3px solid ${theme.colors.ink}`,
          boxShadow: theme.shadows.card,
          padding: 36,
          display: 'flex',
          flexDirection: 'column',
          gap: 20,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <h2 style={{ margin: 0, fontSize: 30, fontWeight: 800, color: theme.colors.textPrimary }}>
            暫時沒空關店？先用這三招救急
          </h2>
          <span
            style={{
              backgroundColor: theme.colors.warningSoft,
              color: theme.colors.warning,
              border: `1px solid ${theme.colors.warningBorder}`,
              fontSize: 17,
              fontWeight: 800,
              padding: '6px 14px',
              borderRadius: theme.radius.pill,
            }}
          >
            先拉封鎖線
          </span>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 20, flex: 1, justifyContent: 'center' }}>
          {data.workarounds.map((item, idx) => {
            const p = spring({
              frame: Math.max(0, frame - 36 - idx * 16),
              fps,
              config: { damping: 18, stiffness: 150 },
            });
            return (
              <div
                key={item.title}
                style={{
                  opacity: p,
                  transform: `translateY(${interpolate(p, [0, 1], [18, 0])}px)`,
                  backgroundColor: theme.colors.warningSoft,
                  border: `1.5px solid ${theme.colors.warningBorder}`,
                  borderRadius: theme.radius.md,
                  padding: '20px 24px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 10,
                }}
              >
                <span style={{ fontSize: 21, fontWeight: 800, color: theme.colors.textPrimary }}>
                  {item.title}
                </span>
                <code
                  style={{
                    fontFamily: theme.fonts.mono,
                    fontSize: 20,
                    fontWeight: 700,
                    color: '#0F172A',
                    backgroundColor: '#FFFFFF',
                    border: `1px solid ${theme.colors.border}`,
                    padding: '12px 16px',
                    borderRadius: 10,
                  }}
                >
                  {item.code}
                </code>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
