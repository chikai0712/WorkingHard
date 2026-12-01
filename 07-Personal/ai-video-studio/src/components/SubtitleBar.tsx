import React from 'react';
import { interpolate, spring, useVideoConfig } from 'remotion';
import { theme } from '../theme';
import type { CaptionCue } from '../types';

interface SubtitleBarProps {
  captions: CaptionCue[];
  currentTimeSec: number;
}

/**
 * Strips TTS-only pronunciation hints `字(ㄏㄤˊ)` -> `字` so viewers never see
 * Zhuyin clutter or get misled by polyphone colors. Only explicit `**keywords**`
 * are highlighted in pop yellow.
 */
const renderCleanSubtitle = (rawText: string): React.ReactNode[] => {
  // Remove TTS-only Zhuyin markers like 行(ㄏㄤˊ) -> 行
  const cleaned = rawText.replace(/([\u4e00-\u9fff])\([ㄅ-ㄩˊˇˋ˙]+\)/g, '$1');
  const parts = cleaned.split(/(\*\*[^*]+\*\*)/g);

  return parts.map((part, idx) => {
    if (!part) return null;

    if (part.startsWith('**') && part.endsWith('**')) {
      return (
        <span
          key={idx}
          style={{
            color: theme.colors.popYellow,
            fontWeight: 900,
            padding: '0 3px',
          }}
        >
          {part.slice(2, -2)}
        </span>
      );
    }

    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
};

export const SubtitleBar: React.FC<SubtitleBarProps> = ({
  captions,
  currentTimeSec,
}) => {
  const { fps } = useVideoConfig();

  const active = captions.find(
    (c) => currentTimeSec >= c.startSec && currentTimeSec < c.endSec
  );

  if (!active) return null;

  const localCueFrame = Math.max(0, (currentTimeSec - active.startSec) * fps);
  const pop = spring({
    frame: localCueFrame,
    fps,
    config: { damping: 16, stiffness: 220 },
  });
  const translateY = interpolate(pop, [0, 1], [10, 0]);

  return (
    <div
      style={{
        position: 'absolute',
        bottom: 26,
        left: 72,
        right: 72,
        display: 'flex',
        justifyContent: 'center',
        zIndex: 20,
        pointerEvents: 'none',
      }}
    >
      <div
        style={{
          opacity: Math.min(1, pop * 1.4),
          transform: `translateY(${translateY}px)`,
          backgroundColor: theme.colors.ink,
          color: '#FFFFFF',
          border: `3px solid ${theme.colors.popYellow}`,
          fontFamily: theme.fonts.sans,
          fontSize: 29,
          fontWeight: 700,
          lineHeight: 1.5,
          padding: '14px 34px',
          borderRadius: theme.radius.lg,
          boxShadow: '7px 7px 0px rgba(15, 23, 42, 0.35)',
          textAlign: 'center',
          maxWidth: 1620,
          letterSpacing: 0.4,
        }}
      >
        {renderCleanSubtitle(active.text)}
      </div>
    </div>
  );
};
