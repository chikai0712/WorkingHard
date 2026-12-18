import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { theme } from '../theme';
import type { ChannelOutroData } from '../types';

interface ChannelOutroProps {
  channelName: string;
  data: ChannelOutroData;
}

/**
 * Reusable Fixed Channel Outro Animation (~12s):
 * Animated 4-step CTA bar: Like (👍) -> Subscribe (訂閱) -> Share (↗ 分享) -> Bell (🔔 開啟小鈴鐺)
 * with synchronized SFX + 2 YouTube End Screen recommendation card slots.
 */
export const ChannelOutro: React.FC<ChannelOutroProps> = ({ channelName, data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  // Timeline keyframes (30fps)
  const LIKE_CLICK = 28;
  const SUB_CLICK = 64;
  const SHARE_CLICK = 100;
  const BELL_CLICK = 138;

  const isLiked = frame >= LIKE_CLICK;
  const isSubbed = frame >= SUB_CLICK;
  const isShared = frame >= SHARE_CLICK;
  const isBelled = frame >= BELL_CLICK;

  const likeBounce = isLiked
    ? spring({ frame: frame - LIKE_CLICK, fps, config: { damping: 9, stiffness: 260 } })
    : 0;
  const subBounce = isSubbed
    ? spring({ frame: frame - SUB_CLICK, fps, config: { damping: 9, stiffness: 260 } })
    : 0;
  const shareBounce = isShared
    ? spring({ frame: frame - SHARE_CLICK, fps, config: { damping: 9, stiffness: 260 } })
    : 0;
  const bellBounce = isBelled
    ? spring({ frame: frame - BELL_CLICK, fps, config: { damping: 7, stiffness: 240 } })
    : 0;

  const bellAngle = isBelled
    ? Math.sin((frame - BELL_CLICK) * 0.65) * Math.exp(-(frame - BELL_CLICK) * 0.05) * 28
    : 0;

  // Animated Pointer gliding across all 4 buttons: Like -> Subscribe -> Share -> Bell
  const pointerX = interpolate(
    frame,
    [10, LIKE_CLICK, 46, SUB_CLICK, 82, SHARE_CLICK, 118, BELL_CLICK, 168],
    [-420, -370, -370, -130, -130, 110, 110, 360, 440],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const pointerY = interpolate(
    frame,
    [
      10,
      LIKE_CLICK,
      LIKE_CLICK + 4,
      SUB_CLICK,
      SUB_CLICK + 4,
      SHARE_CLICK,
      SHARE_CLICK + 4,
      BELL_CLICK,
      BELL_CLICK + 4,
      168,
    ],
    [95, 22, 28, 22, 28, 22, 28, 22, 28, 120],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );
  const pointerOpacity = interpolate(frame, [6, 14, 160, 174], [0, 1, 1, 0], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  const cardsPop = spring({ frame: Math.max(0, frame - 18), fps, config: { damping: 14, stiffness: 160 } });

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(135deg, #0B1120 0%, #1E293B 50%, #0F172A 100%)',
        fontFamily: theme.fonts.sans,
        color: '#FFFFFF',
        padding: '48px 72px 136px',
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'space-between',
        overflow: 'hidden',
      }}
    >
      {/* Crisp micro-animation click SFX for all 4 buttons */}
      <Sequence from={LIKE_CLICK} durationInFrames={15}>
        <Audio src={staticFile('sfx/pop.mp3')} volume={0.42} />
      </Sequence>
      <Sequence from={SUB_CLICK} durationInFrames={15}>
        <Audio src={staticFile('sfx/pop.mp3')} volume={0.46} />
      </Sequence>
      <Sequence from={SHARE_CLICK} durationInFrames={15}>
        <Audio src={staticFile('sfx/pop.mp3')} volume={0.44} />
      </Sequence>
      <Sequence from={BELL_CLICK} durationInFrames={24}>
        <Audio src={staticFile('sfx/ding.mp3')} volume={0.5} />
      </Sequence>

      <div
        style={{
          position: 'absolute',
          inset: 0,
          backgroundImage: 'radial-gradient(rgba(250, 204, 21, 0.13) 2px, transparent 2px)',
          backgroundSize: '34px 34px',
          pointerEvents: 'none',
        }}
      />

      {/* Top Brand Header + 4-Button Animated CTA Bar */}
      <div
        style={{
          zIndex: 5,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 18,
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: 16 }}>
          <span
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: 10,
              backgroundColor: '#09122B',
              color: theme.colors.popYellow,
              fontSize: 24,
              fontWeight: 900,
              padding: '6px 24px 6px 14px',
              borderRadius: 999,
              border: `3px solid ${theme.colors.popYellow}`,
            }}
          >
            <Img
              src={staticFile('branding/logo-transparent-1024x1024.png')}
              style={{ width: 42, height: 42, objectFit: 'contain' }}
            />
            {channelName}
          </span>
          <span style={{ fontSize: 29, fontWeight: 900, color: '#F8FAFC' }}>
            {data.headline}
          </span>
        </div>

        {/* Interactive 4-Button Bar: Like / Subscribe / Share / Bell */}
        <div
          style={{
            position: 'relative',
            backgroundColor: 'rgba(15, 23, 42, 0.92)',
            border: '4px solid #FFFFFF',
            borderRadius: 28,
            padding: '18px 30px',
            boxShadow: '10px 10px 0px rgba(0,0,0,0.45)',
            display: 'flex',
            alignItems: 'center',
            gap: 20,
          }}
        >
          {/* 1. Like */}
          <div
            style={{
              transform: `scale(${1 + Math.sin(likeBounce * Math.PI) * 0.16})`,
              backgroundColor: isLiked ? '#2563EB' : '#334155',
              color: '#FFFFFF',
              border: `3.5px solid ${isLiked ? '#93C5FD' : '#64748B'}`,
              borderRadius: 18,
              padding: '13px 24px',
              fontSize: 26,
              fontWeight: 900,
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              boxShadow: isLiked ? '0 0 22px rgba(37, 99, 235, 0.65)' : 'none',
            }}
          >
            <span>👍</span>
            <span>{isLiked ? '已按讚' : '按讚'}</span>
          </div>

          {/* 2. Subscribe */}
          <div
            style={{
              transform: `scale(${1 + Math.sin(subBounce * Math.PI) * 0.18})`,
              backgroundColor: isSubbed ? '#1E293B' : '#E11D48',
              color: isSubbed ? '#FACC15' : '#FFFFFF',
              border: `3.5px solid ${isSubbed ? '#FACC15' : '#FDA4AF'}`,
              borderRadius: 18,
              padding: '13px 28px',
              fontSize: 26,
              fontWeight: 900,
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              boxShadow: isSubbed ? '0 0 20px rgba(250, 204, 21, 0.45)' : '0 0 18px rgba(225, 29, 72, 0.5)',
            }}
          >
            <span>{isSubbed ? '✓ 已訂閱' : '▶ 訂閱頻道'}</span>
          </div>

          {/* 3. Share */}
          <div
            style={{
              transform: `scale(${1 + Math.sin(shareBounce * Math.PI) * 0.16})`,
              backgroundColor: isShared ? '#059669' : '#334155',
              color: '#FFFFFF',
              border: `3.5px solid ${isShared ? '#6EE7B7' : '#64748B'}`,
              borderRadius: 18,
              padding: '13px 24px',
              fontSize: 26,
              fontWeight: 900,
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              boxShadow: isShared ? '0 0 22px rgba(5, 150, 105, 0.65)' : 'none',
            }}
          >
            <span>↗</span>
            <span>{isShared ? '已分享' : '分享給朋友'}</span>
          </div>

          {/* 4. Notification Bell */}
          <div
            style={{
              transform: `scale(${1 + Math.sin(bellBounce * Math.PI) * 0.2})`,
              backgroundColor: isBelled ? theme.colors.popYellow : '#334155',
              color: isBelled ? theme.colors.ink : '#FFFFFF',
              border: `3.5px solid ${isBelled ? '#FFFFFF' : '#64748B'}`,
              borderRadius: 18,
              padding: '13px 24px',
              fontSize: 26,
              fontWeight: 900,
              display: 'flex',
              alignItems: 'center',
              gap: 10,
              boxShadow: isBelled ? '0 0 26px rgba(250, 204, 21, 0.75)' : 'none',
            }}
          >
            <span style={{ display: 'inline-block', transform: `rotate(${bellAngle}deg)` }}>🔔</span>
            <span>{isBelled ? '小鈴鐺已開' : '開啟小鈴鐺'}</span>
          </div>

          {/* Animated Cursor Pointer */}
          <div
            style={{
              position: 'absolute',
              left: '50%',
              top: '50%',
              transform: `translate(${pointerX}px, ${pointerY}px)`,
              opacity: pointerOpacity,
              fontSize: 46,
              filter: 'drop-shadow(3px 5px 4px rgba(0,0,0,0.6))',
              pointerEvents: 'none',
              zIndex: 20,
            }}
          >
            👆
          </div>
        </div>

        {/* Optional Concrete Audience Discussion Prompt CTA */}
        {data.discussionPrompt && (
          <div
            style={{
              marginTop: 6,
              backgroundColor: theme.colors.popYellow,
              color: theme.colors.ink,
              border: '3.5px solid #FFFFFF',
              borderRadius: theme.radius.pill,
              padding: '10px 32px',
              fontSize: 26,
              fontWeight: 900,
              boxShadow: '6px 6px 0px rgba(0,0,0,0.45)',
            }}
          >
            💬 留言告訴我：{data.discussionPrompt}
          </div>
        )}
      </div>

      {/* Bottom: 2 YouTube End Screen Recommendation Slots */}
      <div
        style={{
          zIndex: 5,
          opacity: Math.min(1, cardsPop * 1.4),
          transform: `translateY(${interpolate(cardsPop, [0, 1], [24, 0])}px)`,
          display: 'grid',
          gridTemplateColumns: '1fr 1fr',
          gap: 36,
          alignItems: 'stretch',
        }}
      >
        <div
          style={{
            backgroundColor: 'rgba(30, 41, 59, 0.86)',
            border: `4px dashed ${theme.colors.popYellow}`,
            borderRadius: 24,
            padding: '28px 32px',
            minHeight: 270,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <span
            style={{
              alignSelf: 'flex-start',
              backgroundColor: theme.colors.popYellow,
              color: theme.colors.ink,
              fontSize: 18,
              fontWeight: 900,
              padding: '5px 16px',
              borderRadius: 999,
            }}
          >
            👈 推薦接著看
          </span>
          <div>
            <div style={{ fontSize: 30, fontWeight: 900, marginBottom: 8 }}>{data.leftCardTitle}</div>
            <div style={{ fontSize: 20, color: '#CBD5E1', fontWeight: 600 }}>{data.leftCardSub}</div>
          </div>
        </div>

        <div
          style={{
            backgroundColor: 'rgba(30, 41, 59, 0.86)',
            border: '4px dashed #60A5FA',
            borderRadius: 24,
            padding: '28px 32px',
            minHeight: 270,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <span
            style={{
              alignSelf: 'flex-start',
              backgroundColor: '#3B82F6',
              color: '#FFFFFF',
              fontSize: 18,
              fontWeight: 900,
              padding: '5px 16px',
              borderRadius: 999,
            }}
          >
            👉 頻道必看精選
          </span>
          <div>
            <div style={{ fontSize: 30, fontWeight: 900, marginBottom: 8 }}>{data.rightCardTitle}</div>
            <div style={{ fontSize: 20, color: '#CBD5E1', fontWeight: 600 }}>{data.rightCardSub}</div>
          </div>
        </div>
      </div>
    </AbsoluteFill>
  );
};
