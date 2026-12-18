import React from 'react';
import { Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { BenchmarkProofData } from '../types';

export const BenchmarkProofCard: React.FC<{ data: BenchmarkProofData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const speedupPop = spring({
    frame: Math.max(0, frame - 42),
    fps,
    config: { damping: 11, stiffness: 210 },
  });

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: '1.05fr 0.95fr',
        gap: 28,
        alignItems: 'stretch',
        paddingTop: 10,
        paddingBottom: 92, // Keeps clean clearance above the bottom-right corner mascot
      }}
    >
      <Sequence from={42} durationInFrames={20}>
        <Audio src={staticFile('sfx/ding.mp3')} volume={0.32} />
      </Sequence>

      {/* Left: Group 1 — 3-Tier Speed / Score Progression (舊版 A -> 預設 B -> 最強 C) */}
      <div
        style={{
          backgroundColor: '#FFFFFF',
          border: `4px solid ${theme.colors.border}`,
          borderRadius: theme.radius.xl,
          boxShadow: theme.shadows.cardSm,
          padding: '24px 28px',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          gap: 16,
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 12 }}>
          <div style={{ fontSize: 27, fontWeight: 900, color: theme.colors.ink }}>
            📊 {data.speedHeading}
          </div>
          <span
            style={{
              backgroundColor: '#EFF6FF',
              color: theme.colors.primary,
              border: `2px solid ${theme.colors.primary}`,
              borderRadius: theme.radius.pill,
              padding: '4px 14px',
              fontSize: 16,
              fontWeight: 800,
              whiteSpace: 'nowrap',
            }}
          >
            來源：{data.sourceLabel}
          </span>
        </div>

        <div style={{ display: 'flex', flexDirection: 'column', gap: 18, flex: 1, justifyContent: 'center' }}>
          {data.tiers.map((tier, idx) => {
            const barSpring = spring({
              frame: Math.max(0, frame - idx * 14),
              fps,
              config: { damping: 15, stiffness: 145 },
            });
            const accent = accentMap[tier.accent];
            const fillPct = Math.max(6, Math.min(100, tier.scorePct)) * barSpring;
            const isTop = idx === data.tiers.length - 1;

            return (
              <div key={idx} style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
                <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'baseline' }}>
                  <span style={{ fontSize: 22, fontWeight: 900, color: theme.colors.ink }}>
                    {isTop ? '⚡ ' : ''}
                    {tier.label}
                  </span>
                  <span
                    style={{
                      backgroundColor: isTop ? theme.colors.popYellow : accent.soft,
                      color: isTop ? theme.colors.ink : accent.main,
                      border: `2.5px solid ${isTop ? theme.colors.ink : accent.border}`,
                      borderRadius: theme.radius.pill,
                      padding: '4px 16px',
                      fontSize: 23,
                      fontWeight: 900,
                    }}
                  >
                    {tier.valueText}
                  </span>
                </div>
                <div
                  style={{
                    width: '100%',
                    height: isTop ? 32 : 24,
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
              </div>
            );
          })}
        </div>
      </div>

      {/* Right: Group 2 — Real-World Task Race (人類時間＋生活比喻 vs AI 時間 -> 倍數＋準確度) */}
      <div
        style={{
          backgroundColor: '#0F172A',
          color: '#FFFFFF',
          border: `4px solid ${theme.colors.border}`,
          borderRadius: theme.radius.xl,
          boxShadow: theme.shadows.floating,
          padding: '24px 28px',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          gap: 16,
        }}
      >
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', gap: 10 }}>
          <div style={{ fontSize: 25, fontWeight: 900, color: theme.colors.popYellow }}>
            ⏱️ {data.taskHeading}
          </div>
          <span
            style={{
              backgroundColor: 'rgba(255,255,255,0.12)',
              border: '1.5px solid rgba(255,255,255,0.28)',
              borderRadius: theme.radius.pill,
              padding: '4px 12px',
              fontSize: 15,
              fontWeight: 700,
              color: '#CBD5E1',
            }}
          >
            {data.benchmarkName}
          </span>
        </div>

        {/* Human vs AI Cards */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: 14 }}>
          <div
            style={{
              backgroundColor: 'rgba(255,255,255,0.08)',
              border: '2.5px solid #475569',
              borderRadius: 18,
              padding: '14px 20px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: 14,
            }}
          >
            <div>
              <div style={{ fontSize: 17, fontWeight: 800, color: '#94A3B8' }}>👤 人類原本花費</div>
              <div style={{ fontSize: 19, fontWeight: 700, color: '#E2E8F0', marginTop: 4 }}>
                大概就是：{data.humanAnalogy}
              </div>
            </div>
            <div style={{ fontSize: 34, fontWeight: 900, color: '#F87171', whiteSpace: 'nowrap' }}>
              {data.humanTime}
            </div>
          </div>

          <div
            style={{
              backgroundColor: 'rgba(37, 99, 235, 0.24)',
              border: '3px solid #60A5FA',
              borderRadius: 18,
              padding: '14px 20px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
              gap: 14,
            }}
          >
            <div>
              <div style={{ fontSize: 17, fontWeight: 800, color: '#93C5FD' }}>⚡ 換新工具實測</div>
              <div style={{ fontSize: 19, fontWeight: 700, color: '#FFFFFF', marginTop: 4 }}>
                ✓ {data.qualityNote}
              </div>
            </div>
            <div style={{ fontSize: 36, fontWeight: 900, color: '#34D399', whiteSpace: 'nowrap' }}>
              {data.aiTime}
            </div>
          </div>
        </div>

        {/* Giant Speedup Multiplier Stamp */}
        <div
          style={{
            opacity: Math.min(1, speedupPop * 1.4),
            transform: `scale(${interpolate(speedupPop, [0, 1], [0.82, 1])})`,
            backgroundColor: theme.colors.popYellow,
            color: theme.colors.ink,
            border: '3.5px solid #FFFFFF',
            borderRadius: 20,
            padding: '14px 22px',
            textAlign: 'center',
            boxShadow: '6px 6px 0px rgba(0,0,0,0.45)',
          }}
        >
          <div style={{ fontSize: 40, fontWeight: 900, letterSpacing: 1 }}>{data.speedupBadge}</div>
        </div>
      </div>
    </div>
  );
};
