import React from 'react';
import { OffthreadVideo, interpolate, staticFile, useCurrentFrame } from 'remotion';
import { theme } from '../theme';
import type { DemoTerminalData } from '../types';
import { TerminalShowcase } from './TerminalShowcase';

/**
 * Reusable Hands-on Demo Wrapper:
 * - When `data.videoPath` is set (e.g. "episodes/ep01-php2shell/demo-audit.mp4"),
 *   renders the recorded screen capture with smooth spotlight zoom + callout sidebar.
 * - When `data.videoPath` is null, seamlessly renders the interactive TerminalShowcase
 *   so the full 5-minute episode is watchable and renderable immediately.
 */
export const DemoVideoFrame: React.FC<{
  data: DemoTerminalData;
  sceneFrames: number;
}> = ({ data, sceneFrames }) => {
  const frame = useCurrentFrame();

  if (!data.videoPath) {
    return (
      <TerminalShowcase
        windowTitle={data.windowTitle}
        commands={data.commands}
        sceneFrames={sceneFrames}
        recordingHint={data.recordingHint}
      />
    );
  }

  // Subtle slow zoom-in on the screen recording for visual engagement
  const zoom = interpolate(frame, [0, sceneFrames], [1, 1.06], {
    extrapolateRight: 'clamp',
  });

  const stepSpan = Math.floor(sceneFrames / Math.max(1, data.commands.length));
  const activeIdx = Math.min(
    data.commands.length - 1,
    Math.floor(frame / Math.max(1, stepSpan))
  );

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: '1.48fr 0.52fr',
        gap: 28,
        alignItems: 'stretch',
      }}
    >
      <div
        style={{
          backgroundColor: theme.colors.bgDarkTerminal,
          borderRadius: theme.radius.xl,
          overflow: 'hidden',
          boxShadow: theme.shadows.floating,
          border: `2px solid ${theme.colors.borderStrong}`,
          position: 'relative',
          height: 540,
        }}
      >
        <OffthreadVideo
          src={staticFile(data.videoPath)}
          muted
          style={{
            width: '100%',
            height: '100%',
            objectFit: 'cover',
            transform: `scale(${zoom})`,
          }}
        />
        <div
          style={{
            position: 'absolute',
            top: 18,
            left: 18,
            backgroundColor: 'rgba(15, 23, 42, 0.85)',
            color: '#FFFFFF',
            fontSize: 16,
            fontWeight: 700,
            padding: '6px 14px',
            borderRadius: theme.radius.pill,
            fontFamily: theme.fonts.mono,
          }}
        >
          LIVE DEMO · {data.windowTitle}
        </div>
      </div>

      <div style={{ display: 'flex', flexDirection: 'column', gap: 18, justifyContent: 'center' }}>
        {data.commands.map((item, idx) => {
          const isCurrent = idx === activeIdx;
          return (
            <div
              key={item.cmd}
              style={{
                backgroundColor: isCurrent ? theme.colors.bgSurface : theme.colors.bgSubtle,
                borderRadius: theme.radius.lg,
                border: `2px solid ${isCurrent ? theme.colors.primary : theme.colors.border}`,
                boxShadow: isCurrent ? theme.shadows.card : 'none',
                padding: '20px 22px',
                opacity: isCurrent ? 1 : 0.45,
              }}
            >
              <div
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 15,
                  fontWeight: 700,
                  color: theme.colors.primary,
                  marginBottom: 8,
                }}
              >
                STEP 0{idx + 1}
              </div>
              <div
                style={{
                  fontSize: 21,
                  fontWeight: 700,
                  color: theme.colors.textPrimary,
                  lineHeight: 1.4,
                }}
              >
                {item.callout}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
