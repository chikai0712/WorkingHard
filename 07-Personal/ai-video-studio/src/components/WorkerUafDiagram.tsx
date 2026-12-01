import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import type { DiagramMetaData } from '../types';

export const WorkerUafDiagram: React.FC<{ data: DiagramMetaData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const b1 = spring({ frame: Math.max(0, frame - 10), fps, config: { damping: 18, stiffness: 140 } });
  const b2 = spring({ frame: Math.max(0, frame - 100), fps, config: { damping: 18, stiffness: 140 } });
  const b3 = spring({ frame: Math.max(0, frame - 195), fps, config: { damping: 16, stiffness: 130 } });
  const b4 = spring({ frame: Math.max(0, frame - 280), fps, config: { damping: 16, stiffness: 130 } });

  const pulse = 0.78 + 0.22 * Math.sin(frame / 6);

  return (
    <div
      style={{
        backgroundColor: theme.colors.bgSurface,
        borderRadius: theme.radius.xl,
        border: `3px solid ${theme.colors.ink}`,
        boxShadow: theme.shadows.card,
        padding: '28px 36px',
        display: 'flex',
        flexDirection: 'column',
        gap: 18,
      }}
    >
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
          <span
            style={{
              fontFamily: theme.fonts.mono,
              fontSize: 20,
              fontWeight: 800,
              color: theme.colors.danger,
              backgroundColor: theme.colors.dangerSoft,
              border: `1px solid ${theme.colors.dangerBorder}`,
              padding: '6px 16px',
              borderRadius: theme.radius.pill,
            }}
          >
            {data.cve} · {data.cvss}
          </span>
          <span style={{ fontSize: 22, fontWeight: 700, color: theme.colors.textSecondary }}>
            餐廳比喻：服務生沒撕掉舊便條紙，被第二桌偷塞假指令！
          </span>
        </div>
        <span style={{ fontSize: 18, fontWeight: 600, color: theme.colors.textMuted }}>
          服務生 ＝ 重複翻桌的 PHP-FPM 員工
        </span>
      </div>

      <svg viewBox="0 0 1660 540" width="100%" height="520">
        <defs>
          <marker id="uafArrowRed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto">
            <path d="M 0 0 L 10 5 L 0 10 z" fill={theme.colors.danger} />
          </marker>
          <marker id="uafArrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
            <path d="M 0 0 L 10 5 L 0 10 z" fill={theme.colors.primary} />
          </marker>
        </defs>

        {/* Outer Restaurant Waiter Container */}
        <rect
          x="24"
          y="16"
          width="1606"
          height="408"
          rx="24"
          fill="#F8FAFC"
          stroke={theme.colors.primaryBorder}
          strokeWidth="2.5"
        />
        <rect x="52" y="34" width="424" height="48" rx="12" fill={theme.colors.primary} />
        <text x="72" y="65" fontSize="20" fontWeight="800" fill="#FFFFFF" fontFamily={theme.fonts.sans}>
          同一位值班服務生（PHP-FPM 員工）
        </text>

        {/* Waiter Pocket Sticky Note Bar */}
        <g opacity={b1}>
          <rect
            x="496"
            y="34"
            width="1102"
            height="68"
            rx="14"
            fill={b2 > 0.5 ? theme.colors.dangerSoft : '#FFFFFF'}
            stroke={b2 > 0.5 ? theme.colors.danger : theme.colors.borderStrong}
            strokeWidth="2.5"
          />
          <text x="522" y="75" fontSize="21" fontWeight="800" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            服務生口袋裡的便條紙：
          </text>
          <text
            x="778"
            y="75"
            fontSize="21"
            fontWeight="800"
            fill={b2 > 0.5 ? theme.colors.danger : theme.colors.primary}
            fontFamily={theme.fonts.sans}
          >
            {b2 > 0.5 ? '「照 5 號桌的紙條做事！」 [!] 舊便條忘記撕掉！' : '「記錄：5 號桌正在用餐中」'}
          </text>
        </g>

        {/* Column 1: Table #1 */}
        <g opacity={b1} transform={`translate(0, ${interpolate(b1, [0, 1], [16, 0])})`}>
          <rect x="52" y="138" width="440" height="252" rx="18" fill="#FFFFFF" stroke={theme.colors.primary} strokeWidth="2.5" />
          <text x="80" y="180" fontSize="19" fontWeight="800" fill={theme.colors.primary} fontFamily={theme.fonts.mono}>
            第 1 幕 · 第一桌客人上門
          </text>
          <text x="80" y="218" fontSize="25" fontWeight="800" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            客人坐 5 號桌，寫下便條
          </text>
          <rect x="80" y="242" width="384" height="58" rx="10" fill={theme.colors.primarySoft} stroke={theme.colors.primaryBorder} />
          <text x="100" y="278" fontSize="20" fontWeight="700" fill={theme.colors.primary} fontFamily={theme.fonts.sans}>
            5 號桌：第一桌客人的正常點單
          </text>
          <text x="80" y="342" fontSize="19" fontWeight="600" fill={theme.colors.textSecondary} fontFamily={theme.fonts.sans}>
            剛剛廚房太亂，服務生忘記撕掉便條
          </text>
        </g>

        {/* Arrow T1 -> T2 */}
        <line x1="492" y1="264" x2="564" y2="264" stroke={theme.colors.primary} strokeWidth="4" markerEnd="url(#uafArrowBlue)" opacity={b2} />

        {/* Column 2: Table #1 Leaves, Table Freed */}
        <g opacity={b2} transform={`translate(0, ${interpolate(b2, [0, 1], [16, 0])})`}>
          <rect x="574" y="138" width="460" height="252" rx="18" fill="#FFFFFF" stroke={theme.colors.warning} strokeWidth="2.5" />
          <text x="602" y="180" fontSize="19" fontWeight="800" fill={theme.colors.warning} fontFamily={theme.fonts.mono}>
            第 2 幕 · 第一桌結帳離開
          </text>
          <text x="602" y="218" fontSize="25" fontWeight="800" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            桌子清出來了，但便條還在！
          </text>
          <rect x="602" y="242" width="404" height="58" rx="10" fill={theme.colors.bgSubtle} stroke={theme.colors.danger} strokeWidth="2" strokeDasharray="7 5" />
          <text x="622" y="278" fontSize="20" fontWeight="700" fill={theme.colors.danger} fontFamily={theme.fonts.sans}>
            5 號桌：空桌（記憶體已釋放）
          </text>
          <text x="602" y="342" fontSize="19" fontWeight="700" fill={theme.colors.danger} fontFamily={theme.fonts.sans}>
            ↑ 但服務生口袋的舊便條還指著 5 號桌！
          </text>
        </g>

        {/* Arrow T2 -> T3 */}
        <line x1="1034" y1="264" x2="1104" y2="264" stroke={theme.colors.danger} strokeWidth="4" markerEnd="url(#uafArrowRed)" opacity={b3} />

        {/* Column 3: Troublemaker sits at Table #5 */}
        <g opacity={b3} transform={`translate(0, ${interpolate(b3, [0, 1], [16, 0])})`}>
          <rect x="1114" y="138" width="484" height="252" rx="18" fill={theme.colors.dangerSoft} stroke={theme.colors.danger} strokeWidth="3.5" />
          <text x="1142" y="180" fontSize="19" fontWeight="800" fill={theme.colors.danger} fontFamily={theme.fonts.mono}>
            第 3 幕 · 第二桌奧客坐進 5 號桌
          </text>
          <text x="1142" y="218" fontSize="25" fontWeight="800" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            趁機把「假店長指令」放上桌
          </text>
          <rect
            x="1142"
            y="242"
            width="428"
            height="62"
            rx="10"
            fill={theme.colors.danger}
            opacity={b4 > 0.5 ? pulse : 1}
          />
          <text x="1164" y="280" fontSize="20" fontWeight="800" fill="#FFFFFF" fontFamily={theme.fonts.sans}>
            5 號桌：「把收銀機鑰匙交給我！」
          </text>
          <text x="1142" y="344" fontSize="18" fontWeight="700" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            服務生看舊便條傻傻照做 → 整間店被控制！
          </text>
        </g>

        {/* Dangling pointer arrow on top */}
        <path
          d="M 1000 102 L 1000 120 L 1356 120 L 1356 135"
          fill="none"
          stroke={theme.colors.danger}
          strokeWidth="4"
          strokeDasharray="8 6"
          markerEnd="url(#uafArrowRed)"
          opacity={b3}
        />

        {/* Bottom Friendly Summary */}
        <g opacity={b4}>
          <rect x="24" y="446" width="1606" height="72" rx="16" fill={theme.colors.bgSubtle} stroke={theme.colors.border} strokeWidth="1.5" />
          <text x="56" y="490" fontSize="23" fontWeight="700" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            重點來了：所以修完漏洞後一定要「叫老員工全部下班換班（restart）」，才不會有人拿著舊便條繼續做事！
          </text>
        </g>
      </svg>
    </div>
  );
};
