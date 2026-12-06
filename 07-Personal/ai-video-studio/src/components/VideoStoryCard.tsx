import React from 'react';
import {
  Img,
  Loop,
  OffthreadVideo,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { accentMap, theme } from '../theme';
import type { VideoStoryData } from '../types';

const AnimatedComicCanvas: React.FC<{ variant: VideoStoryData['variant'] }> = ({
  variant,
}) => {
  const frame = useCurrentFrame();
  const bounce = Math.sin(frame / 5) * 8;
  const shake = Math.sin(frame / 2.2) * 5;
  const floatSlow = Math.sin(frame / 10) * 6;
  const alarmFlash = 0.55 + 0.45 * Math.sin(frame / 3.5);

  if (variant === 'kitchen-panic') {
    return (
      <svg viewBox="0 0 960 540" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
        <defs>
          <linearGradient id="kitchenBg" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#FFF7ED" />
            <stop offset="100%" stopColor="#FFEDD5" />
          </linearGradient>
        </defs>
        <rect width="960" height="540" fill="url(#kitchenBg)" />
        {/* Kitchen Counter */}
        <rect x="60" y="370" width="840" height="120" rx="20" fill="#CBD5E1" stroke="#64748B" strokeWidth="4" />
        <rect x="60" y="355" width="840" height="28" rx="10" fill="#94A3B8" />

        {/* Flashing Red Alarm Light */}
        <g opacity={alarmFlash}>
          <circle cx="445" cy="108" r="28" fill="#FEE2E2" />
          <circle cx="445" cy="108" r="15" fill="#DC2626" />
          <text x="480" y="116" fontSize="22" fontWeight="900" fill="#DC2626" fontFamily={theme.fonts.sans}>
            嗶嗶嗶！爆單啦！！
          </text>
        </g>

        {/* Giant Mountain of Order Tickets */}
        <g transform={`translate(${shake}, 0)`}>
          <rect x="110" y="170" width="275" height="190" rx="16" fill="#FFFFFF" stroke="#DC2626" strokeWidth="4" />
          <text x="136" y="218" fontSize="24" fontWeight="900" fill="#DC2626" fontFamily={theme.fonts.sans}>
            巨無霸點餐單
          </text>
          <text x="136" y="262" fontSize="21" fontWeight="800" fill="#0F172A" fontFamily={theme.fonts.sans}>
            招牌炒飯 x 100,000
          </text>
          <text x="136" y="300" fontSize="20" fontWeight="700" fill="#475569" fontFamily={theme.fonts.sans}>
            備註：現在立刻馬上！
          </text>
          <text x="136" y="340" fontSize="18" fontWeight="800" fill="#EA580C" fontFamily={theme.fonts.mono}>
            [流理台已塞爆 999%]
          </text>
        </g>

        {/* Panicking Chef running away */}
        <g transform={`translate(${540 + Math.min(180, frame * 0.6)}, ${165 + bounce})`}>
          {/* Chef Hat */}
          <ellipse cx="90" cy="30" rx="46" ry="26" fill="#FFFFFF" stroke="#0F172A" strokeWidth="3.5" />
          <rect x="52" y="34" width="76" height="32" rx="6" fill="#FFFFFF" stroke="#0F172A" strokeWidth="3.5" />
          {/* Head */}
          <circle cx="90" cy="94" r="34" fill="#FDE68A" stroke="#0F172A" strokeWidth="3.5" />
          {/* Shocked Eyes & Mouth */}
          <circle cx="78" cy="88" r="5" fill="#0F172A" />
          <circle cx="102" cy="88" r="5" fill="#0F172A" />
          <ellipse cx="90" cy="108" rx="9" ry="12" fill="#DC2626" />
          {/* Body */}
          <rect x="56" y="130" width="68" height="82" rx="18" fill="#FFFFFF" stroke="#0F172A" strokeWidth="3.5" />
          {/* Speech Bubble */}
          <rect x="-135" y="-26" width="218" height="48" rx="20" fill="#DC2626" />
          <text x="-112" y="5" fontSize="21" fontWeight="900" fill="#FFFFFF" fontFamily={theme.fonts.sans}>
            我不幹啦！先溜！
          </text>
        </g>
      </svg>
    );
  }

  if (variant === 'waiter-note') {
    return (
      <svg viewBox="0 0 960 540" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
        <defs>
          <linearGradient id="diningBg" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stopColor="#EFF6FF" />
            <stop offset="100%" stopColor="#DBEAFE" />
          </linearGradient>
        </defs>
        <rect width="960" height="540" fill="url(#diningBg)" />

        {/* Table #5 */}
        <rect x="110" y="340" width="320" height="34" rx="12" fill="#92400E" />
        <rect x="245" y="374" width="50" height="110" fill="#78350F" />
        <rect x="195" y="476" width="150" height="18" rx="8" fill="#78350F" />
        <rect x="130" y="294" width="108" height="42" rx="10" fill="#0F172A" />
        <text x="150" y="322" fontSize="22" fontWeight="800" fill="#FFFFFF" fontFamily={theme.fonts.sans}>
          5 號桌
        </text>

        {/* Sneaky Fake Boss Note on Table #5 */}
        <g transform={`translate(250, ${225 + floatSlow})`}>
          <rect width="220" height="112" rx="12" fill="#FEF08A" stroke="#CA8A04" strokeWidth="3.5" />
          <text x="18" y="36" fontSize="20" fontWeight="900" fill="#DC2626" fontFamily={theme.fonts.sans}>
            奧客偷放假紙條：
          </text>
          <text x="18" y="68" fontSize="21" fontWeight="800" fill="#0F172A" fontFamily={theme.fonts.sans}>
            「我是店長！快把
          </text>
          <text x="18" y="96" fontSize="21" fontWeight="800" fill="#0F172A" fontFamily={theme.fonts.sans}>
            收銀機鑰匙交給我」
          </text>
        </g>

        {/* Clueless Waiter saluting */}
        <g transform={`translate(610, ${160 + bounce * 0.5})`}>
          <circle cx="95" cy="70" r="38" fill="#FDE68A" stroke="#0F172A" strokeWidth="3.5" />
          <circle cx="82" cy="64" r="5" fill="#0F172A" />
          <circle cx="108" cy="64" r="5" fill="#0F172A" />
          <path d="M 80 84 Q 95 96 110 84" fill="none" stroke="#0F172A" strokeWidth="3.5" strokeLinecap="round" />
          <rect x="52" y="112" width="86" height="130" rx="20" fill="#1E293B" stroke="#0F172A" strokeWidth="3.5" />
          {/* Bowtie */}
          <polygon points="95,126 78,116 78,136" fill="#DC2626" />
          <polygon points="95,126 112,116 112,136" fill="#DC2626" />
          {/* Old Sticky Note in Pocket */}
          <rect x="102" y="164" width="54" height="44" rx="6" fill="#FEF08A" stroke="#DC2626" strokeWidth="3" />
          <text x="108" y="191" fontSize="14" fontWeight="900" fill="#DC2626" fontFamily={theme.fonts.sans}>舊便條</text>

          {/* Speech Bubble */}
          <rect x="-125" y="-26" width="290" height="54" rx="22" fill="#2563EB" />
          <text x="-102" y="8" fontSize="21" fontWeight="900" fill="#FFFFFF" fontFamily={theme.fonts.sans}>
            收到！照 5 號桌紙條辦理！
          </text>
        </g>
      </svg>
    );
  }

  // shift-change
  return (
    <svg viewBox="0 0 960 540" width="100%" height="100%" preserveAspectRatio="xMidYMid slice">
      <defs>
        <linearGradient id="shiftBg" x1="0" y1="0" x2="0" y2="1">
          <stop offset="0%" stopColor="#ECFDF5" />
          <stop offset="100%" stopColor="#D1FAE5" />
        </linearGradient>
      </defs>
      <rect width="960" height="540" fill="url(#shiftBg)" />

      {/* Big Restart Sign */}
      <rect x="275" y="42" width="410" height="68" rx="34" fill="#059669" />
      <text x="315" y="85" fontSize="28" fontWeight="900" fill="#FFFFFF" fontFamily={theme.fonts.sans}>
        全體換班！systemctl restart
      </text>

      {/* Tired Old Staff clocking out left */}
      <g transform={`translate(${120 - Math.min(60, frame * 0.25)}, ${195 + floatSlow * 0.5})`} opacity={0.75}>
        <circle cx="80" cy="60" r="34" fill="#E2E8F0" stroke="#64748B" strokeWidth="3.5" />
        <text x="62" y="68" fontSize="22" fontWeight="900" fill="#64748B">X  X</text>
        <rect x="44" y="98" width="72" height="108" rx="18" fill="#94A3B8" stroke="#475569" strokeWidth="3" />
        <rect x="-10" y="218" width="190" height="44" rx="12" fill="#FEE2E2" stroke="#DC2626" strokeWidth="2.5" />
        <text x="10" y="246" fontSize="19" fontWeight="800" fill="#DC2626" fontFamily={theme.fonts.sans}>
          舊員工打卡下班！
        </text>
      </g>

      {/* Big Green Arrow */}
      <path d="M 410 295 H 530 M 498 265 L 534 295 L 498 325" fill="none" stroke="#059669" strokeWidth="10" strokeLinecap="round" strokeLinejoin="round" />

      {/* Energetic New Staff clocking in right */}
      <g transform={`translate(630, ${185 + bounce * 0.6})`}>
        <circle cx="90" cy="60" r="36" fill="#FDE68A" stroke="#059669" strokeWidth="4" />
        <circle cx="77" cy="54" r="5" fill="#0F172A" />
        <circle cx="103" cy="54" r="5" fill="#0F172A" />
        <path d="M 74 72 Q 90 88 106 72" fill="none" stroke="#059669" strokeWidth="4" strokeLinecap="round" />
        <rect x="50" y="100" width="80" height="114" rx="18" fill="#059669" stroke="#047857" strokeWidth="3.5" />
        <text x="64" y="162" fontSize="22" fontWeight="900" fill="#FFFFFF" fontFamily={theme.fonts.mono}>NEW</text>
        <rect x="-15" y="226" width="215" height="46" rx="12" fill="#FFFFFF" stroke="#059669" strokeWidth="3" />
        <text x="8" y="256" fontSize="20" fontWeight="900" fill="#059669" fontFamily={theme.fonts.sans}>
          新班上線 · 安心睡覺！
        </text>
      </g>
    </svg>
  );
};

export const VideoStoryCard: React.FC<{ data: VideoStoryData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const cardIn = spring({
    frame,
    fps,
    config: { damping: 18, stiffness: 150 },
  });

  // Smooth Ken Burns cinematic motion for 3D Pixar storyboard artwork
  const kbScale = interpolate(frame, [0, 540], [1.02, 1.14], {
    extrapolateRight: 'clamp',
  });
  const kbPanX = interpolate(
    frame,
    [0, 540],
    data.variant === 'kitchen-panic' ? [-14, 18] : data.variant === 'waiter-note' ? [14, -14] : [-12, 12],
    { extrapolateRight: 'clamp' }
  );
  const panicShake =
    data.variant === 'kitchen-panic' && frame > 45 && frame < 110
      ? Math.sin(frame * 2.1) * 4
      : 0;

  return (
    <div
      style={{
        display: 'grid',
        gridTemplateColumns: '1.38fr 0.62fr',
        gap: 30,
        alignItems: 'stretch',
        opacity: cardIn,
        transform: `translateY(${interpolate(cardIn, [0, 1], [20, 0])}px)`,
      }}
    >
      {/* Left: Video B-Roll Cinema Player (Real MP4, Animated 3D Pixar Storyboard, or Comic Fallback) */}
      <div
        style={{
          backgroundColor: theme.colors.bgSurface,
          borderRadius: theme.radius.xl,
          border: `3.5px solid ${theme.colors.ink}`,
          boxShadow: theme.shadows.floating,
          overflow: 'hidden',
          position: 'relative',
          height: 540,
        }}
      >
        {data.clipPath ? (
          <Loop durationInFrames={150}>
            <OffthreadVideo
              src={staticFile(data.clipPath)}
              muted
              style={{ width: '100%', height: '100%', objectFit: 'cover' }}
            />
          </Loop>
        ) : data.imagePath ? (
          <Img
            src={staticFile(data.imagePath)}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              transform: `scale(${kbScale}) translate(${kbPanX + panicShake}px, ${panicShake * 0.5}px)`,
            }}
          />
        ) : (
          <AnimatedComicCanvas variant={data.variant} />
        )}

        {/* Top-left Story Badge + Tech Mapping Chips */}
        <div
          style={{
            position: 'absolute',
            top: 16,
            left: 16,
            right: 16,
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            flexWrap: 'wrap',
            gap: 10,
          }}
        >
          <div
            style={{
              backgroundColor: theme.colors.ink,
              color: theme.colors.popYellow,
              border: `2.5px solid ${theme.colors.popYellow}`,
              fontSize: 18,
              fontWeight: 900,
              padding: '7px 18px',
              borderRadius: theme.radius.pill,
            }}
          >
            {data.sceneBadge}
          </div>

          {data.mappingChips && data.mappingChips.length > 0 && (
            <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap' }}>
              {data.mappingChips.map((chip) => (
                <span
                  key={chip}
                  style={{
                    backgroundColor: '#FFFFFF',
                    color: theme.colors.ink,
                    border: `2.5px solid ${theme.colors.ink}`,
                    boxShadow: '3px 3px 0px #0F172A',
                    fontSize: 16,
                    fontWeight: 800,
                    padding: '5px 14px',
                    borderRadius: theme.radius.pill,
                  }}
                >
                  {chip}
                </span>
              ))}
            </div>
          )}
        </div>

        {/* Bottom-right ComfyUI clip hint only when neither clip nor 3D artwork is set */}
        {!data.clipPath && !data.imagePath && (
          <div
            style={{
              position: 'absolute',
              bottom: 14,
              right: 14,
              backgroundColor: 'rgba(255, 255, 255, 0.92)',
              color: theme.colors.textSecondary,
              border: `1px solid ${theme.colors.borderStrong}`,
              fontSize: 14,
              fontWeight: 700,
              padding: '6px 14px',
              borderRadius: theme.radius.pill,
              fontFamily: theme.fonts.mono,
            }}
          >
            可替換 Wan 2.2 短片：{data.clipSlotHint}
          </div>
        )}
      </div>

      {/* Right: Bouncing Comic Dialogue & Punchline Stack */}
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'space-between',
          gap: 18,
        }}
      >
        <div style={{ display: 'flex', flexDirection: 'column', gap: 18 }}>
          {data.bubbles.map((bubble, idx) => {
            const p = spring({
              frame: Math.max(0, frame - 14 - idx * 36),
              fps,
              config: { damping: 14, stiffness: 150 },
            });
            const accent = accentMap[bubble.accent];

            return (
              <div
                key={bubble.speaker + idx}
                style={{
                  opacity: p,
                  transform: `translateX(${interpolate(p, [0, 1], [28, 0])}px)`,
                  backgroundColor: theme.colors.bgSurface,
                  borderRadius: theme.radius.lg,
                  border: `3px solid ${theme.colors.ink}`,
                  borderLeft: `10px solid ${accent.main}`,
                  boxShadow: theme.shadows.cardSm,
                  padding: '16px 22px',
                  display: 'flex',
                  flexDirection: 'column',
                  gap: 6,
                }}
              >
                <span
                  style={{
                    alignSelf: 'flex-start',
                    fontSize: 16,
                    fontWeight: 800,
                    color: accent.main,
                    backgroundColor: accent.soft,
                    padding: '4px 12px',
                    borderRadius: theme.radius.pill,
                  }}
                >
                  {bubble.speaker}
                </span>
                <span
                  style={{
                    fontSize: 23,
                    fontWeight: 700,
                    color: theme.colors.textPrimary,
                    lineHeight: 1.45,
                  }}
                >
                  {bubble.line}
                </span>
              </div>
            );
          })}
        </div>

        {/* Punchline Takeaway Box */}
        <div
          style={{
            backgroundColor: theme.colors.popYellow,
            border: `3px solid ${theme.colors.ink}`,
            boxShadow: theme.shadows.cardSm,
            borderRadius: theme.radius.lg,
            padding: '16px 22px',
          }}
        >
          <div style={{ fontSize: 16, fontWeight: 900, color: theme.colors.danger, marginBottom: 4 }}>
            小白秒懂重點
          </div>
          <div style={{ fontSize: 21, fontWeight: 900, color: theme.colors.ink, lineHeight: 1.4 }}>
            {data.takeaway}
          </div>
        </div>
      </div>
    </div>
  );
};
