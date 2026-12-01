import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { TerminalCommandItem } from '../types';

interface TerminalShowcaseProps {
  windowTitle: string;
  commands: TerminalCommandItem[];
  sceneFrames: number;
  recordingHint?: string;
}

export const TerminalShowcase: React.FC<TerminalShowcaseProps> = ({
  windowTitle,
  commands,
  sceneFrames,
  recordingHint,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const stepSpan = Math.floor((sceneFrames - 60) / Math.max(1, commands.length));

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: '1.48fr 0.52fr',
        gap: 28,
        alignItems: 'stretch',
      }}
    >
      {/* Left: Crisp Terminal Window */}
      <div
        style={{
          backgroundColor: theme.colors.bgDarkTerminal,
          borderRadius: theme.radius.xl,
          boxShadow: theme.shadows.floating,
          overflow: 'hidden',
          border: '1.5px solid #334155',
          display: 'flex',
          flexDirection: 'column',
          minHeight: 540,
        }}
      >
        {/* macOS Window Chrome */}
        <div
          style={{
            backgroundColor: '#1E293B',
            padding: '14px 22px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderBottom: '1px solid #334155',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <span style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: '#EF4444' }} />
            <span style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: '#F59E0B' }} />
            <span style={{ width: 13, height: 13, borderRadius: 99, backgroundColor: '#10B981' }} />
            <span
              style={{
                marginLeft: 14,
                fontFamily: theme.fonts.mono,
                fontSize: 17,
                fontWeight: 600,
                color: '#CBD5E1',
              }}
            >
              {windowTitle}
            </span>
          </div>
          {recordingHint && (
            <span
              style={{
                fontFamily: theme.fonts.mono,
                fontSize: 14,
                color: '#94A3B8',
              }}
            >
              TERMINAL DEMO MODE
            </span>
          )}
        </div>

        {/* Terminal Body */}
        <div
          style={{
            padding: '28px 30px',
            fontFamily: theme.fonts.mono,
            fontSize: 20,
            lineHeight: 1.65,
            color: '#E2E8F0',
            display: 'flex',
            flexDirection: 'column',
            gap: 24,
          }}
        >
          {commands.map((item, idx) => {
            const startFrame = 12 + idx * stepSpan;
            if (frame < startFrame) return null;

            const elapsed = frame - startFrame;
            const charsVisible = Math.min(item.cmd.length, Math.floor(elapsed * 1.8));
            const typedCmd = item.cmd.slice(0, charsVisible);
            const showOutput = elapsed > Math.ceil(item.cmd.length / 1.8) + 8;
            const accent = accentMap[item.highlight];

            const isCurrent =
              frame >= startFrame &&
              (idx === commands.length - 1 || frame < 12 + (idx + 1) * stepSpan);

            return (
              <div
                key={item.cmd}
                style={{
                  borderLeft: `4px solid ${isCurrent ? accent.main : '#334155'}`,
                  paddingLeft: 18,
                  backgroundColor: isCurrent ? 'rgba(255,255,255,0.04)' : 'transparent',
                  borderRadius: '0 10px 10px 0',
                  paddingTop: 6,
                  paddingBottom: 8,
                }}
              >
                <div style={{ display: 'flex', gap: 10, color: '#38BDF8', fontWeight: 700 }}>
                  <span>$</span>
                  <span style={{ color: '#F8FAFC', wordBreak: 'break-all' }}>
                    {typedCmd}
                    {!showOutput && (
                      <span
                        style={{
                          display: 'inline-block',
                          width: 10,
                          height: 22,
                          marginLeft: 4,
                          backgroundColor: '#38BDF8',
                          verticalAlign: 'middle',
                        }}
                      />
                    )}
                  </span>
                </div>

                {showOutput && (
                  <div style={{ marginTop: 8, display: 'flex', flexDirection: 'column', gap: 4 }}>
                    {item.output.map((line, lIdx) => {
                      const isAlertLine = line.includes('[!]');
                      const isOkLine = line.includes('[OK');
                      return (
                        <div
                          key={lIdx}
                          style={{
                            color: isAlertLine
                              ? '#FCA5A5'
                              : isOkLine
                                ? '#6EE7B7'
                                : '#CBD5E1',
                            fontWeight: isAlertLine || isOkLine ? 700 : 500,
                            fontSize: 18,
                          }}
                        >
                          {line}
                        </div>
                      );
                    })}
                  </div>
                )}
              </div>
            );
          })}
        </div>
      </div>

      {/* Right: Synced Step Callout Cards */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 20, justifyContent: 'center' }}>
        {commands.map((item, idx) => {
          const startFrame = 12 + idx * stepSpan;
          const active = frame >= startFrame;
          const p = spring({
            frame: Math.max(0, frame - startFrame),
            fps,
            config: { damping: 18, stiffness: 150 },
          });
          const accent = accentMap[item.highlight];

          return (
            <div
              key={item.callout}
              style={{
                opacity: active ? p : 0.25,
                transform: `translateX(${active ? interpolate(p, [0, 1], [20, 0]) : 0}px)`,
                backgroundColor: active ? theme.colors.bgSurface : theme.colors.bgSubtle,
                borderRadius: theme.radius.lg,
                border: `2px solid ${active ? accent.main : theme.colors.border}`,
                boxShadow: active ? theme.shadows.card : 'none',
                padding: '22px 24px',
                display: 'flex',
                flexDirection: 'column',
                gap: 8,
              }}
            >
              <span
                style={{
                  alignSelf: 'flex-start',
                  fontFamily: theme.fonts.mono,
                  fontSize: 15,
                  fontWeight: 800,
                  color: accent.main,
                  backgroundColor: accent.soft,
                  padding: '4px 12px',
                  borderRadius: theme.radius.pill,
                }}
              >
                STEP 0{idx + 1}
              </span>
              <span
                style={{
                  fontSize: 22,
                  fontWeight: 700,
                  color: theme.colors.textPrimary,
                  lineHeight: 1.45,
                }}
              >
                {item.callout}
              </span>
            </div>
          );
        })}

        {recordingHint && (
          <div
            style={{
              marginTop: 6,
              fontSize: 15,
              fontWeight: 600,
              color: theme.colors.textMuted,
              backgroundColor: theme.colors.bgSubtle,
              border: `1px dashed ${theme.colors.borderStrong}`,
              borderRadius: theme.radius.md,
              padding: '12px 16px',
            }}
          >
            實作錄影插槽：{recordingHint}
          </div>
        )}
      </div>
    </div>
  );
};
