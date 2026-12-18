import React from 'react';
import { Audio, Sequence, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from 'remotion';
import { accentMap, theme } from '../theme';
import type { PhoneChatMockupData } from '../types';

interface PhoneChatMockupProps {
  data: PhoneChatMockupData;
}

export const PhoneChatMockup: React.FC<PhoneChatMockupProps> = ({ data }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const phonePop = spring({ frame, fps, config: { damping: 14, stiffness: 165 } });
  const isLockscreen = data.variant === 'lockscreen';

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '0.95fr 1.15fr', gap: 28, height: '100%', alignItems: 'stretch' }}>
      {/* Left: Smartphone Interactive Chat OR Lockscreen Notification Frame */}
      <div
        style={{
          transform: `translateY(${interpolate(phonePop, [0, 1], [24, 0])}px)`,
          backgroundColor: '#0F172A',
          border: `5px solid ${theme.colors.border}`,
          borderRadius: 42,
          boxShadow: theme.shadows.floating,
          padding: 14,
          display: 'flex',
          flexDirection: 'column',
          ...(isLockscreen
            ? { maxWidth: 470, width: '100%', justifySelf: 'center' }
            : {}),
        }}
      >
        {isLockscreen ? (
          <div
            style={{
              flex: 1,
              background:
                'linear-gradient(160deg, #0F172A 0%, #1E3A8A 48%, #0EA5E9 100%)',
              borderRadius: 26,
              overflow: 'hidden',
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'center',
              padding: '22px 20px 24px',
              position: 'relative',
            }}
          >
            {/* Dynamic Island pill */}
            <div
              style={{
                width: 118,
                height: 26,
                borderRadius: 999,
                backgroundColor: '#020617',
                marginBottom: 20,
              }}
            />

            {/* Lockscreen Date & Clock */}
            <div
              style={{
                fontSize: 19,
                fontWeight: 700,
                color: 'rgba(255,255,255,0.88)',
                letterSpacing: 1,
              }}
            >
              {data.lockDate ?? '12月15日 星期二'}
            </div>
            <div
              style={{
                fontSize: 82,
                fontWeight: 900,
                color: '#FFFFFF',
                lineHeight: 1.05,
                letterSpacing: -2,
                textShadow: '0 6px 24px rgba(15, 23, 42, 0.35)',
                marginBottom: 26,
              }}
            >
              {data.lockTime ?? '07:30'}
            </div>

            {/* Animated Slide-In Lockscreen Notifications + Ding SFX */}
            <div style={{ width: '100%', display: 'flex', flexDirection: 'column', gap: 14 }}>
              {(data.notifications ?? []).map((notif, idx) => {
                const startFrame = Math.round((notif.appearSec ?? (0.5 + idx * 1.1)) * fps);
                const pop = spring({
                  frame: Math.max(0, frame - startFrame),
                  fps,
                  config: { damping: 13, stiffness: 210 },
                });
                const isVisible = frame >= startFrame;

                return (
                  <React.Fragment key={idx}>
                    <Sequence from={startFrame} durationInFrames={Math.round(1.5 * fps)}>
                      <Audio src={staticFile('sfx/ding.mp3')} volume={0.28} />
                    </Sequence>
                    <div
                      style={{
                        opacity: isVisible ? Math.min(1, pop * 1.5) : 0,
                        transform: `translateY(${interpolate(pop, [0, 1], [-36, 0])}px) scale(${interpolate(pop, [0, 1], [0.92, 1])})`,
                        backgroundColor: 'rgba(255, 255, 255, 0.94)',
                        border: `3px solid ${theme.colors.ink}`,
                        borderRadius: 22,
                        padding: '14px 18px',
                        boxShadow: '0 10px 26px rgba(15, 23, 42, 0.32)',
                        display: 'flex',
                        flexDirection: 'column',
                        gap: 6,
                      }}
                    >
                      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
                        <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                          <span style={{ fontSize: 20 }}>{notif.icon ?? '⚡'}</span>
                          <span style={{ fontSize: 16, fontWeight: 900, color: theme.colors.primary }}>
                            {notif.app}
                          </span>
                        </div>
                        <span style={{ fontSize: 14, fontWeight: 700, color: '#64748B' }}>
                          {notif.time}
                        </span>
                      </div>
                      <div style={{ fontSize: 20, fontWeight: 900, color: theme.colors.ink }}>
                        {notif.title}
                      </div>
                      <div
                        style={{
                          fontSize: 17,
                          fontWeight: 600,
                          color: '#334155',
                          lineHeight: 1.4,
                        }}
                      >
                        {notif.body}
                      </div>
                    </div>
                  </React.Fragment>
                );
              })}
            </div>
          </div>
        ) : (
        <div
          style={{
            flex: 1,
            backgroundColor: '#F8FAFC',
            borderRadius: 24,
            overflow: 'hidden',
            display: 'flex',
            flexDirection: 'column',
          }}
        >
          {/* App Top Bar */}
          <div
            style={{
              backgroundColor: theme.colors.ink,
              color: '#FFFFFF',
              padding: '14px 20px',
              display: 'flex',
              justifyContent: 'space-between',
              alignItems: 'center',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
              <div
                style={{
                  width: 14,
                  height: 14,
                  borderRadius: 999,
                  backgroundColor: '#34D399',
                  boxShadow: '0 0 10px #34D399',
                }}
              />
              <span style={{ fontSize: 22, fontWeight: 900 }}>{data.appName}</span>
            </div>
            <span
              style={{
                backgroundColor: theme.colors.popYellow,
                color: theme.colors.ink,
                fontSize: 15,
                fontWeight: 900,
                padding: '4px 12px',
                borderRadius: theme.radius.pill,
              }}
            >
              {data.appStatus}
            </span>
          </div>

          {/* Chat Bubbles */}
          <div style={{ padding: '18px 18px', display: 'flex', flexDirection: 'column', gap: 12, flex: 1 }}>
            {data.messages.map((msg, idx) => {
              const msgPop = spring({
                frame: Math.max(0, frame - idx * 24 - 6),
                fps,
                config: { damping: 14, stiffness: 190 },
              });
              const isUser = msg.sender === 'user';
              const isStatus = msg.sender === 'status';

              if (isStatus) {
                return (
                  <div
                    key={idx}
                    style={{
                      opacity: Math.min(1, msgPop * 1.4),
                      transform: `scale(${interpolate(msgPop, [0, 1], [0.9, 1])})`,
                      alignSelf: 'center',
                      backgroundColor: '#FEF3C7',
                      color: '#92400E',
                      border: `2px solid #F59E0B`,
                      borderRadius: theme.radius.pill,
                      padding: '6px 16px',
                      fontSize: 16,
                      fontWeight: 800,
                    }}
                  >
                    ⚡ {msg.text}
                  </div>
                );
              }

              return (
                <div
                  key={idx}
                  style={{
                    opacity: Math.min(1, msgPop * 1.4),
                    transform: `translateY(${interpolate(msgPop, [0, 1], [14, 0])}px)`,
                    alignSelf: isUser ? 'flex-end' : 'flex-start',
                    maxWidth: '92%',
                    backgroundColor: isUser ? theme.colors.primary : '#FFFFFF',
                    color: isUser ? '#FFFFFF' : theme.colors.ink,
                    border: `2.5px solid ${theme.colors.border}`,
                    borderRadius: 18,
                    padding: '12px 16px',
                    fontSize: 18,
                    fontWeight: 700,
                    lineHeight: 1.4,
                    boxShadow: '3px 3px 0px #0F172A',
                  }}
                >
                  {msg.text}
                </div>
              );
            })}
          </div>
        </div>
        )}
      </div>

      {/* Right: Step-by-Step Plain Action Guide */}
      <div
        style={{
          display: 'flex',
          flexDirection: 'column',
          gap: 16,
          justifyContent: isLockscreen ? 'flex-start' : 'center',
          paddingTop: isLockscreen ? 16 : 0,
        }}
      >
        <div
          style={{
            fontSize: 28,
            fontWeight: 900,
            color: theme.colors.ink,
            paddingLeft: 4,
          }}
        >
          {data.sideTitle}
        </div>
        {data.sideSteps.map((s, idx) => {
          const stepPop = spring({
            frame: Math.max(0, frame - idx * 18 - 10),
            fps,
            config: { damping: 14, stiffness: 180 },
          });
          const accent = accentMap[s.accent];
          return (
            <div
              key={idx}
              style={{
                opacity: Math.min(1, stepPop * 1.4),
                transform: `translateX(${interpolate(stepPop, [0, 1], [34, 0])}px)`,
                backgroundColor: '#FFFFFF',
                border: `3.5px solid ${theme.colors.border}`,
                borderRadius: theme.radius.lg,
                boxShadow: theme.shadows.cardSm,
                padding: '16px 22px',
                display: 'flex',
                alignItems: 'flex-start',
                gap: 16,
              }}
            >
              <div
                style={{
                  backgroundColor: accent.main,
                  color: '#FFFFFF',
                  border: `2.5px solid ${theme.colors.border}`,
                  borderRadius: 14,
                  minWidth: 52,
                  height: 52,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 22,
                  fontWeight: 900,
                }}
              >
                {s.step}
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 4 }}>
                <div style={{ fontSize: 23, fontWeight: 900, color: theme.colors.ink }}>{s.label}</div>
                <div style={{ fontSize: 19, fontWeight: 600, color: theme.colors.textSecondary, lineHeight: 1.35 }}>
                  {s.detail}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
