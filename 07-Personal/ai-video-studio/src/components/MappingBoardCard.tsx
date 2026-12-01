import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { MappingBoardData } from '../types';

/**
 * S02 Comedy Pivot + 1-to-1 Tech-to-Restaurant Mapping Board:
 * - First `pivotDurationSec` seconds: EXAGGERATED slam-in shock screen
 *   ("都聽不懂對不對？！") with micro screen-shake and comic burst!
 * - Remaining scene: Smooth transition into a lively 2-column 1-to-1
 *   mapping table showing exactly what each restaurant character corresponds to.
 */
export const MappingBoardCard: React.FC<{ data: MappingBoardData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const pivotFrames = Math.round(data.pivotDurationSec * fps);

  if (frame < pivotFrames) {
    const slam = spring({
      frame,
      fps,
      config: { damping: 9, stiffness: 220 },
    });
    const shakeDecay = Math.max(0, 1 - frame / 24);
    const shakeX = Math.sin(frame * 2.2) * 14 * shakeDecay;
    const shakeY = Math.cos(frame * 2.7) * 10 * shakeDecay;
    const stickerPop = spring({
      frame: Math.max(0, frame - 16),
      fps,
      config: { damping: 11, stiffness: 190 },
    });

    return (
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          justifyContent: 'center',
          gap: 28,
          transform: `translate(${shakeX}px, ${shakeY}px)`,
        }}
      >
        <div
          style={{
            transform: `scale(${interpolate(stickerPop, [0, 1], [0.4, 1])}) rotate(-4deg)`,
            opacity: stickerPop,
            backgroundColor: theme.colors.popYellow,
            color: theme.colors.ink,
            border: `4px solid ${theme.colors.ink}`,
            boxShadow: '7px 7px 0px #0F172A',
            borderRadius: theme.radius.pill,
            padding: '12px 34px',
            fontSize: 30,
            fontWeight: 900,
          }}
        >
          {data.shockSticker}
        </div>

        <div
          style={{
            transform: `scale(${interpolate(slam, [0, 1], [2.1, 1])}) rotate(-1.5deg)`,
            opacity: Math.min(1, slam * 1.5),
            backgroundColor: theme.colors.danger,
            color: '#FFFFFF',
            border: `5px solid ${theme.colors.ink}`,
            boxShadow: '14px 14px 0px #0F172A',
            borderRadius: 34,
            padding: '44px 72px',
            textAlign: 'center',
          }}
        >
          <div style={{ fontSize: 82, fontWeight: 900, letterSpacing: 2, lineHeight: 1.15 }}>
            {data.shockHeadline}
          </div>
          <div
            style={{
              marginTop: 18,
              fontSize: 34,
              fontWeight: 800,
              color: theme.colors.popYellow,
            }}
          >
            {data.shockSubline}
          </div>
        </div>
      </div>
    );
  }

  // Phase 2: 1-to-1 Tech Term <-> Restaurant Analogy Mapping Table
  const boardFrame = frame - pivotFrames;

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: '1fr 1fr',
        gap: 22,
      }}
    >
      {data.items.map((item, idx) => {
        const p = spring({
          frame: Math.max(0, boardFrame - idx * 14),
          fps,
          config: { damping: 14, stiffness: 165 },
        });
        const colors = accentMap[item.accent];

        return (
          <div
            key={item.techTerm}
            style={{
              opacity: p,
              transform: `translateY(${interpolate(p, [0, 1], [26, 0])}px) scale(${interpolate(p, [0, 1], [0.95, 1])})`,
              backgroundColor: theme.colors.bgSurface,
              borderRadius: theme.radius.lg,
              border: `3px solid ${theme.colors.ink}`,
              boxShadow: theme.shadows.cardSm,
              padding: '22px 26px',
              display: 'flex',
              flexDirection: 'column',
              gap: 12,
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 12 }}>
              <span
                style={{
                  fontFamily: theme.fonts.mono,
                  fontSize: 21,
                  fontWeight: 800,
                  color: theme.colors.ink,
                  backgroundColor: '#F1F5F9',
                  border: `2px solid ${theme.colors.ink}`,
                  padding: '6px 14px',
                  borderRadius: 12,
                }}
              >
                {item.techTerm}
              </span>
              <span style={{ fontSize: 26, fontWeight: 900, color: colors.main }}>➔</span>
              <span
                style={{
                  fontSize: 24,
                  fontWeight: 900,
                  color: '#FFFFFF',
                  backgroundColor: colors.main,
                  border: `2.5px solid ${theme.colors.ink}`,
                  boxShadow: '3px 3px 0px #0F172A',
                  padding: '6px 16px',
                  borderRadius: 12,
                }}
              >
                {item.restaurantRole}
              </span>
            </div>
            <div style={{ fontSize: 20, fontWeight: 700, color: theme.colors.textSecondary }}>
              {item.note}
            </div>
          </div>
        );
      })}
    </div>
  );
};
