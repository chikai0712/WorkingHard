import React from 'react';
import { Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { ColdWaterData } from '../types';

export const ColdWaterCard: React.FC<{
  data: ColdWaterData;
  sceneFrames: number;
}> = ({ data, sceneFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const count = Math.max(1, data.items.length);
  const activeIdx = Math.min(count - 1, Math.floor((frame / Math.max(1, sceneFrames)) * count));

  return (
    <div
      style={{
        display: 'flex',
        flexDirection: 'column',
        gap: 20,
        height: '100%',
        justifyContent: 'flex-start',
        paddingTop: 12,
      }}
    >
      {/* Fixed-Order 3 Cold-Water Buckets: Risk -> Barrier -> Money (Money last for max comments!) */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: `repeat(${count}, 1fr)`,
          gap: 20,
          alignItems: 'stretch',
        }}
      >
        {data.items.map((item, idx) => {
          const revealFrame = Math.round((sceneFrames / count) * idx);
          const pop = spring({
            frame: Math.max(0, frame - Math.min(idx * 12, revealFrame)),
            fps,
            config: { damping: 14, stiffness: 175 },
          });
          const isActive = idx === activeIdx;
          const accent = accentMap[item.accent];

          return (
            <React.Fragment key={item.order + idx}>
              {idx > 0 && (
                <Sequence from={revealFrame} durationInFrames={14}>
                  <Audio src={staticFile('sfx/pop.mp3')} volume={0.26} />
                </Sequence>
              )}
              <div
                style={{
                  opacity: Math.min(1, pop * 1.4),
                  transform: `translateY(${interpolate(pop, [0, 1], [22, 0])}px) scale(${isActive ? 1.02 : 0.98})`,
                  backgroundColor: isActive ? '#FFFFFF' : 'rgba(255,255,255,0.92)',
                  border: `4px solid ${isActive ? accent.main : theme.colors.border}`,
                  borderRadius: theme.radius.xl,
                  boxShadow: isActive ? `0 0 0 4px ${accent.soft}, 8px 8px 0px #0F172A` : theme.shadows.cardSm,
                  padding: '22px 22px',
                  display: 'flex',
                  flexDirection: 'column',
                  justifyContent: 'space-between',
                  gap: 18,
                  minHeight: 410,
                }}
              >
                <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
                  {/* Header Badge */}
                  <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 8 }}>
                    <span
                      style={{
                        backgroundColor: accent.main,
                        color: '#FFFFFF',
                        border: `2.5px solid ${theme.colors.ink}`,
                        borderRadius: theme.radius.pill,
                        padding: '5px 14px',
                        fontSize: 18,
                        fontWeight: 900,
                      }}
                    >
                      ⚠️ 注意 {item.order}｜{item.category}
                    </span>
                    {isActive && (
                      <span
                        style={{
                          backgroundColor: theme.colors.popYellow,
                          color: theme.colors.ink,
                          borderRadius: theme.radius.pill,
                          padding: '3px 10px',
                          fontSize: 15,
                          fontWeight: 900,
                        }}
                      >
                        ▶ 重點
                      </span>
                    )}
                  </div>

                  {/* Headline */}
                  <div style={{ fontSize: 27, fontWeight: 900, color: theme.colors.ink, lineHeight: 1.3 }}>
                    {item.headline}
                  </div>

                  {/* Official Claim */}
                  <div
                    style={{
                      backgroundColor: '#F1F5F9',
                      borderLeft: '6px solid #64748B',
                      borderRadius: 12,
                      padding: '12px 14px',
                    }}
                  >
                    <div style={{ fontSize: 16, fontWeight: 800, color: '#475569' }}>官方說法</div>
                    <div style={{ fontSize: 20, fontWeight: 700, color: '#1E293B', marginTop: 4, lineHeight: 1.4 }}>
                      {item.officialClaim}
                    </div>
                  </div>
                </div>

                {/* Reality Check */}
                <div
                  style={{
                    backgroundColor: accent.soft,
                    border: `2.5px solid ${accent.border}`,
                    borderRadius: 14,
                    padding: '14px 16px',
                  }}
                >
                  <div style={{ fontSize: 16, fontWeight: 900, color: accent.main }}>⚠️ 現實門檻／未說清的事</div>
                  <div style={{ fontSize: 21, fontWeight: 800, color: theme.colors.ink, marginTop: 4, lineHeight: 1.4 }}>
                    {item.realityCheck}
                  </div>
                </div>
              </div>
            </React.Fragment>
          );
        })}
      </div>

      {/* Bottom Trust Banner (padded right to leave clean safe zone for corner mascot) */}
      <div
        style={{
          marginRight: 168,
          backgroundColor: theme.colors.ink,
          color: '#FFFFFF',
          border: `3.5px solid ${theme.colors.popYellow}`,
          borderRadius: theme.radius.lg,
          padding: '13px 24px',
          display: 'flex',
          alignItems: 'center',
          gap: 14,
        }}
      >
        <span
          style={{
            backgroundColor: theme.colors.popYellow,
            color: theme.colors.ink,
            borderRadius: theme.radius.pill,
            padding: '4px 14px',
            fontSize: 18,
            fontWeight: 900,
            whiteSpace: 'nowrap',
          }}
        >
          重點提醒
        </span>
        <span style={{ fontSize: 21, fontWeight: 800 }}>{data.bannerNote}</span>
      </div>
    </div>
  );
};
