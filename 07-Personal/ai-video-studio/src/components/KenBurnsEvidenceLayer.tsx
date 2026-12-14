import React from 'react';
import { Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { KenBurnsEvidenceData } from '../types';

interface KenBurnsEvidenceLayerProps {
  data: KenBurnsEvidenceData;
}

export const KenBurnsEvidenceLayer: React.FC<KenBurnsEvidenceLayerProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const scale = interpolate(frame, [0, 360], [1.0, 1.03], { extrapolateRight: 'clamp' });
  const boxPop = spring({
    frame: Math.max(0, frame - 18),
    fps,
    config: { damping: 12, stiffness: 190 },
  });

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1.25fr 0.95fr', gap: 24, height: '100%' }}>
      {/* Left: Browser Evidence Capture with Ken Burns + Highlight Box */}
      <div
        style={{
          backgroundColor: '#FFFFFF',
          border: `4px solid ${theme.colors.border}`,
          borderRadius: theme.radius.xl,
          boxShadow: theme.shadows.card,
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        {/* Browser Chrome Bar */}
        <div
          style={{
            backgroundColor: '#1E293B',
            color: '#F8FAFC',
            padding: '10px 16px',
            display: 'flex',
            alignItems: 'center',
            gap: 12,
            borderBottom: `3px solid ${theme.colors.border}`,
          }}
        >
          <div style={{ display: 'flex', gap: 7 }}>
            <div style={{ width: 12, height: 12, borderRadius: 999, backgroundColor: '#FB7185' }} />
            <div style={{ width: 12, height: 12, borderRadius: 999, backgroundColor: '#FACC15' }} />
            <div style={{ width: 12, height: 12, borderRadius: 999, backgroundColor: '#34D399' }} />
          </div>
          <div
            style={{
              flex: 1,
              backgroundColor: '#0F172A',
              borderRadius: 999,
              padding: '4px 14px',
              fontFamily: theme.fonts.mono,
              fontSize: 15,
              color: '#94A3B8',
              whiteSpace: 'nowrap',
              overflow: 'hidden',
              textOverflow: 'ellipsis',
            }}
          >
            {data.sourceUrl}
          </div>
          <span
            style={{
              backgroundColor: theme.colors.popYellow,
              color: theme.colors.ink,
              fontSize: 14,
              fontWeight: 900,
              padding: '3px 10px',
              borderRadius: theme.radius.pill,
            }}
          >
            {data.dateTag}
          </span>
        </div>

        {/* Captured Screenshot or Editorial Clipping */}
        <div style={{ flex: 1, position: 'relative', overflow: 'hidden', backgroundColor: '#F1F5F9' }}>
          {data.imagePath ? (
            <Img
              src={staticFile(data.imagePath)}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                objectPosition: 'top center',
                transform: `scale(${scale})`,
              }}
            />
          ) : (
            <div
              style={{
                padding: 30,
                display: 'flex',
                flexDirection: 'column',
                justifyContent: 'center',
                height: '100%',
                gap: 14,
              }}
            >
              <div style={{ fontSize: 18, fontWeight: 900, color: theme.colors.primary }}>
                官方公告 / 新聞實證 · {data.sourceName}
              </div>
              <div style={{ fontSize: 32, fontWeight: 900, color: theme.colors.ink, lineHeight: 1.3 }}>
                {data.headline}
              </div>
            </div>
          )}

          {/* Animated Focus Highlight Overlay */}
          {data.focusBox && (
            <div
              style={{
                position: 'absolute',
                top: `${data.focusBox.topPct}%`,
                left: `${data.focusBox.leftPct}%`,
                width: `${data.focusBox.widthPct}%`,
                height: `${data.focusBox.heightPct}%`,
                border: `4px solid ${theme.colors.danger}`,
                borderRadius: 14,
                backgroundColor: 'rgba(225, 29, 72, 0.12)',
                transform: `scale(${interpolate(boxPop, [0, 1], [1.12, 1])})`,
                opacity: Math.min(1, boxPop * 1.4),
                boxShadow: '0 0 0 4px rgba(255,255,255,0.85)',
              }}
            >
              <div
                style={{
                  position: 'absolute',
                  top: 10,
                  left: 12,
                  backgroundColor: theme.colors.danger,
                  color: '#FFFFFF',
                  fontSize: 16,
                  fontWeight: 900,
                  padding: '4px 14px',
                  borderRadius: theme.radius.pill,
                  whiteSpace: 'nowrap',
                  boxShadow: '2px 2px 0px rgba(0,0,0,0.35)',
                }}
              >
                {data.focusBox.label}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Right: Highlighted Key Facts */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 14, justifyContent: 'center' }}>
        <div
          style={{
            backgroundColor: theme.colors.ink,
            color: '#FFFFFF',
            borderRadius: theme.radius.lg,
            padding: '14px 20px',
            border: `3px solid ${theme.colors.popYellow}`,
          }}
        >
          <div style={{ fontSize: 15, fontWeight: 800, color: theme.colors.popYellow, marginBottom: 4 }}>
            來源查證 · {data.sourceName}
          </div>
          <div style={{ fontSize: 24, fontWeight: 900, lineHeight: 1.3 }}>{data.headline}</div>
        </div>

        {data.highlights.map((h, idx) => {
          const itemPop = spring({
            frame: Math.max(0, frame - idx * 14 - 10),
            fps,
            config: { damping: 14, stiffness: 185 },
          });
          const accent = accentMap[h.accent];
          return (
            <div
              key={idx}
              style={{
                opacity: Math.min(1, itemPop * 1.4),
                transform: `translateX(${interpolate(itemPop, [0, 1], [28, 0])}px)`,
                backgroundColor: '#FFFFFF',
                border: `3.5px solid ${theme.colors.border}`,
                borderRadius: theme.radius.lg,
                boxShadow: theme.shadows.cardSm,
                padding: '14px 18px',
                display: 'flex',
                flexDirection: 'column',
                gap: 6,
              }}
            >
              <span
                style={{
                  alignSelf: 'flex-start',
                  backgroundColor: accent.soft,
                  color: accent.main,
                  border: `2px solid ${accent.border}`,
                  borderRadius: theme.radius.pill,
                  padding: '3px 12px',
                  fontSize: 16,
                  fontWeight: 900,
                }}
              >
                {h.tag}
              </span>
              <div style={{ fontSize: 21, fontWeight: 800, color: theme.colors.ink, lineHeight: 1.35 }}>
                {h.text}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
