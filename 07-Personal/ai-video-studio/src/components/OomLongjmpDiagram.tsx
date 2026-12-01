import React from 'react';
import { interpolate, spring, useCurrentFrame, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import type { DiagramMetaData } from '../types';

export const OomLongjmpDiagram: React.FC<{ data: DiagramMetaData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const s1 = spring({ frame: Math.max(0, frame - 8), fps, config: { damping: 18, stiffness: 140 } });
  const s2 = spring({ frame: Math.max(0, frame - 80), fps, config: { damping: 18, stiffness: 140 } });
  const s3 = spring({ frame: Math.max(0, frame - 170), fps, config: { damping: 16, stiffness: 130 } });
  const s4 = spring({ frame: Math.max(0, frame - 260), fps, config: { damping: 16, stiffness: 130 } });

  const jumpDashOffset = interpolate(frame, [170, 265], [920, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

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
            餐廳比喻：流理台被點爆 → 廚師嚇到中途落跑！
          </span>
        </div>
        <span style={{ fontSize: 18, fontWeight: 600, color: theme.colors.textMuted }}>
          流理台 ＝ 記憶體上限（memory_limit）
        </span>
      </div>

      <svg
        viewBox="0 0 1660 540"
        width="100%"
        height="520"
        style={{ overflow: 'visible' }}
      >
        <defs>
          <marker id="arrowBlue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
            <path d="M 0 0 L 10 5 L 0 10 z" fill={theme.colors.primary} />
          </marker>
          <marker id="arrowRed" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="8" markerHeight="8" orient="auto">
            <path d="M 0 0 L 10 5 L 0 10 z" fill={theme.colors.danger} />
          </marker>
          <marker id="arrowSlate" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="7" markerHeight="7" orient="auto">
            <path d="M 0 0 L 10 5 L 0 10 z" fill={theme.colors.borderStrong} />
          </marker>
        </defs>

        {/* STEP 1: Troublemaker Customer */}
        <g opacity={s1} transform={`translate(0, ${interpolate(s1, [0, 1], [18, 0])})`}>
          <rect
            x="24"
            y="140"
            width="310"
            height="216"
            rx="20"
            fill={theme.colors.primarySoft}
            stroke={theme.colors.primary}
            strokeWidth="3"
          />
          <text x="52" y="186" fontSize="18" fontWeight="800" fill={theme.colors.primary} fontFamily={theme.fonts.mono}>
            第 1 幕 · 奧客上門
          </text>
          <text x="52" y="232" fontSize="28" fontWeight="800" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            塞進超巨無霸點餐單
          </text>
          <rect x="52" y="256" width="254" height="38" rx="8" fill="#FFFFFF" stroke={theme.colors.primaryBorder} />
          <text x="68" y="281" fontSize="18" fontWeight="700" fill={theme.colors.primary} fontFamily={theme.fonts.sans}>
            特製檔案上傳請求
          </text>
          <text x="52" y="330" fontSize="19" fontWeight="600" fill={theme.colors.textSecondary} fontFamily={theme.fonts.sans}>
            故意塞爆廚房小流理台！
          </text>
        </g>

        {/* Arrow 1 -> 2 */}
        <line
          x1="334"
          y1="248"
          x2="412"
          y2="248"
          stroke={theme.colors.primary}
          strokeWidth="4"
          markerEnd="url(#arrowBlue)"
          opacity={s2}
        />

        {/* STEP 2: Kitchen Prep Overflows */}
        <g opacity={s2} transform={`translate(0, ${interpolate(s2, [0, 1], [18, 0])})`}>
          <rect
            x="420"
            y="110"
            width="380"
            height="274"
            rx="20"
            fill="#FFFFFF"
            stroke={theme.colors.warning}
            strokeWidth="3"
          />
          <text x="448" y="154" fontSize="18" fontWeight="800" fill={theme.colors.warning} fontFamily={theme.fonts.mono}>
            第 2 幕 · 廚房備料中
          </text>
          <text x="448" y="196" fontSize="26" fontWeight="800" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            廚師菜才切到一半...
          </text>

          <rect x="448" y="220" width="154" height="58" rx="10" fill={theme.colors.successSoft} stroke={theme.colors.success} strokeWidth="2" />
          <text x="466" y="247" fontSize="16" fontWeight="800" fill={theme.colors.success} fontFamily={theme.fonts.sans}>備料 A [切好]</text>
          <text x="466" y="268" fontSize="15" fontWeight="600" fill={theme.colors.textSecondary} fontFamily={theme.fonts.sans}>正常裝盒完成</text>

          <rect x="616" y="220" width="156" height="58" rx="10" fill={theme.colors.dangerSoft} stroke={theme.colors.danger} strokeWidth="2" strokeDasharray="6 4" />
          <text x="630" y="247" fontSize="16" fontWeight="800" fill={theme.colors.danger} fontFamily={theme.fonts.sans}>備料 B [半成品]</text>
          <text x="630" y="268" fontSize="15" fontWeight="600" fill={theme.colors.danger} fontFamily={theme.fonts.sans}>沒切完、盒子沒蓋</text>

          <rect x="448" y="302" width="324" height="54" rx="12" fill={theme.colors.danger} />
          <text x="462" y="336" fontSize="19" fontWeight="800" fill="#FFFFFF" fontFamily={theme.fonts.sans}>
            ! 警報大響：流理台爆掉了 (OOM)
          </text>
        </g>

        {/* Skipped Normal Path */}
        <g opacity={s2 * 0.65}>
          <line x1="800" y1="248" x2="866" y2="248" stroke={theme.colors.borderStrong} strokeWidth="3" strokeDasharray="6 6" markerEnd="url(#arrowSlate)" />
          <rect x="876" y="185" width="266" height="124" rx="16" fill={theme.colors.bgSubtle} stroke={theme.colors.borderStrong} strokeWidth="2" strokeDasharray="8 6" />
          <text x="908" y="236" fontSize="22" fontWeight="700" fill={theme.colors.textMuted} fontFamily={theme.fonts.sans}>
            好好收完檯面再走
          </text>
          <text x="932" y="272" fontSize="19" fontWeight="700" fill={theme.colors.danger} fontFamily={theme.fonts.sans}>
            ✕ 廚師直接跳過！
          </text>
        </g>

        {/* STEP 3: Red Curved Escape Arc */}
        <g opacity={s3}>
          <path
            d="M 605 110 C 710 18, 1210 18, 1380 122"
            fill="none"
            stroke={theme.colors.danger}
            strokeWidth="6"
            strokeDasharray="920"
            strokeDashoffset={jumpDashOffset}
            markerEnd="url(#arrowRed)"
          />
          <rect x="815" y="12" width="380" height="52" rx="26" fill={theme.colors.danger} />
          <text x="844" y="45" fontSize="22" fontWeight="800" fill="#FFFFFF" fontFamily={theme.fonts.sans}>
            廚師嚇到中途落跑（longjmp）！
          </text>
        </g>

        {/* STEP 4: Cleanup Staff Chaos */}
        <g opacity={s4} transform={`translate(0, ${interpolate(s4, [0, 1], [18, 0])})`}>
          <rect
            x="1216"
            y="128"
            width="414"
            height="276"
            rx="20"
            fill={theme.colors.dangerSoft}
            stroke={theme.colors.danger}
            strokeWidth="3.5"
          />
          <text x="1244" y="172" fontSize="18" fontWeight="800" fill={theme.colors.danger} fontFamily={theme.fonts.mono}>
            第 3 幕 · 善後阿姨進場
          </text>
          <text x="1244" y="216" fontSize="28" fontWeight="800" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            誤把半成品照常亂清一通
          </text>
          <text x="1244" y="256" fontSize="21" fontWeight="600" fill={theme.colors.textSecondary} fontFamily={theme.fonts.sans}>
            以為檯面整理好了，結果越清越亂
          </text>

          <rect
            x="1244"
            y="286"
            width="358"
            height="90"
            rx="14"
            fill="#FFFFFF"
            stroke={theme.colors.danger}
            strokeWidth="2.5"
            opacity={pulse}
          />
          <text x="1268" y="324" fontSize="23" fontWeight="900" fill={theme.colors.danger} fontFamily={theme.fonts.sans}>
            廚房系統大錯亂（記憶體損壞）
          </text>
          <text x="1268" y="356" fontSize="19" fontWeight="700" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            壞人就能趁亂溜進來亂改指令！
          </text>
        </g>

        {/* Bottom Friendly Summary */}
        <g opacity={s4}>
          <rect x="24" y="440" width="1606" height="72" rx="16" fill={theme.colors.bgSubtle} stroke={theme.colors.border} strokeWidth="1.5" />
          <text x="56" y="484" fontSize="23" fontWeight="700" fill={theme.colors.textPrimary} fontFamily={theme.fonts.sans}>
            一句話記住：奧客故意塞爆流理台 → 廚師中途落跑沒收尾 → 善後阿姨亂清一通，整間廚房大亂套！
          </text>
        </g>
      </svg>
    </div>
  );
};
