import React from 'react';
import {
  Audio,
  Img,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { accentMap, theme } from '../theme';
import type { TutorialStepData } from '../types';

interface TutorialStepCardProps {
  data: TutorialStepData;
  sceneFrames?: number;
}

/**
 * Dynamic Hands-on Setup & Demonstration Card (Anti-PPT Design):
 * - Supports REAL MP4 screen recordings (`videoPath`) playing live inside the window frame
 * - Supports REAL logged-in webpage screenshots (`imagePath`) with smooth Ken Burns zoom,
 *   animated `focusBox` highlights, `soulPreview` floating setup card, and `animatedFolders`
 *   sequential folder-creation & click choreography!
 * - Auto-spotlights the right-side action steps sequentially across `sceneFrames` so every
 *   tutorial scene stays visually alive throughout its narration.
 */
export const TutorialStepCard: React.FC<TutorialStepCardProps> = ({
  data,
  sceneFrames = 900,
}) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();

  const panelPop = spring({ frame, fps, config: { damping: 14, stiffness: 170 } });
  const scale = interpolate(frame, [0, Math.max(480, sceneFrames)], [1.0, 1.035], {
    extrapolateRight: 'clamp',
  });

  const uiRows = data.uiRows ?? [];
  const clickFrames = uiRows.map((_, idx) => 55 + idx * 75);

  // Active step spotlight index across scene duration
  const stepCount = Math.max(1, data.steps.length);
  const framesPerStep = sceneFrames / stepCount;
  const activeStepIdx = Math.min(stepCount - 1, Math.floor(frame / framesPerStep));
  const promptHighlight = frame >= sceneFrames * 0.62;

  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1.1fr 1fr', gap: 24, height: '100%' }}>
      {/* Left: Real Screen Recording / Real Screenshot / Live Interactive Toggle Demo */}
      <div
        style={{
          transform: `translateY(${interpolate(panelPop, [0, 1], [18, 0])}px)`,
          backgroundColor: '#FFFFFF',
          border: `4px solid ${theme.colors.border}`,
          borderRadius: theme.radius.xl,
          boxShadow: theme.shadows.card,
          overflow: 'hidden',
          display: 'flex',
          flexDirection: 'column',
        }}
      >
        {/* Top Window / App Header */}
        <div
          style={{
            backgroundColor: '#0F172A',
            color: '#FFFFFF',
            padding: '12px 18px',
            display: 'flex',
            alignItems: 'center',
            justifyContent: 'space-between',
            borderBottom: `3px solid ${theme.colors.border}`,
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 12, height: 12, borderRadius: 999, backgroundColor: '#FB7185' }} />
            <div style={{ width: 12, height: 12, borderRadius: 999, backgroundColor: '#FACC15' }} />
            <div style={{ width: 12, height: 12, borderRadius: 999, backgroundColor: '#34D399' }} />
            <span style={{ fontSize: 17, fontWeight: 800, color: '#E2E8F0', marginLeft: 8 }}>
              {data.screenHeader}
            </span>
          </div>
          <span
            style={{
              backgroundColor: theme.colors.popYellow,
              color: theme.colors.ink,
              fontSize: 15,
              fontWeight: 900,
              padding: '3px 12px',
              borderRadius: 999,
            }}
          >
            {data.menuPath}
          </span>
        </div>

        {/* Visual Body Priority: 1. Real MP4 Screen Recording -> 2. Real Screenshot -> 3. Live Animated Toggle UI */}
        {data.videoPath ? (
          <div
            style={{
              flex: 1,
              position: 'relative',
              overflow: 'hidden',
              backgroundColor: '#0F172A',
              display: 'flex',
              flexDirection: 'column',
            }}
          >
            <div style={{ flex: 1, overflow: 'hidden', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
              <OffthreadVideo
                src={staticFile(data.videoPath)}
                muted
                style={{ width: '100%', height: '100%', objectFit: 'contain' }}
              />
            </div>
            {data.calloutBanner && (
              <div
                style={{
                  margin: '10px 14px 14px',
                  backgroundColor: 'rgba(15, 23, 42, 0.96)',
                  color: theme.colors.popYellow,
                  border: `3px solid ${theme.colors.popYellow}`,
                  borderRadius: 14,
                  padding: '10px 16px',
                  fontSize: 19,
                  fontWeight: 900,
                }}
              >
                🎬 {data.calloutBanner}
              </div>
            )}
          </div>
        ) : data.imagePath ? (
          <div
            style={{
              flex: 1,
              position: 'relative',
              overflow: 'hidden',
              backgroundColor: '#FFFFFF',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'space-between',
            }}
          >
            <div style={{ flex: 1, overflow: 'hidden', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: 6, position: 'relative' }}>
              {(() => {
                const steps = data.focusSteps ?? [];
                let activeImagePath = data.imagePath;
                if (steps.length > 0) {
                  for (const st of steps) {
                    if (frame >= Math.round(st.startSec * fps) && st.imagePath) {
                      activeImagePath = st.imagePath;
                    }
                  }
                }
                return (
                  <Img
                    src={staticFile(activeImagePath!)}
                    style={{
                      width: '100%',
                      height: '100%',
                      objectFit: 'contain',
                      transform: `scale(${scale})`,
                    }}
                  />
                );
              })()}

              {/* Timed Moving Red FocusBox + Simulated Toggle-OFF + Warning Shield Overlay */}
              {data.focusSteps && data.focusSteps.length > 0 ? (() => {
                const steps = data.focusSteps;
                let activeIdx = 0;
                for (let i = 0; i < steps.length; i++) {
                  if (frame >= Math.round(steps[i].startSec * fps)) {
                    activeIdx = i;
                  }
                }
                const cur = steps[activeIdx];
                const prev = activeIdx > 0 ? steps[activeIdx - 1] : cur;
                const curStartF = Math.round(cur.startSec * fps);
                const moveSpring = spring({
                  frame: Math.max(0, frame - curStartF),
                  fps,
                  config: { damping: 14, stiffness: 190 },
                });
                const isSameImg = (cur.imagePath ?? data.imagePath) === (prev.imagePath ?? data.imagePath);
                const topPct = isSameImg ? interpolate(moveSpring, [0, 1], [prev.topPct, cur.topPct]) : cur.topPct;
                const leftPct = isSameImg ? interpolate(moveSpring, [0, 1], [prev.leftPct, cur.leftPct]) : cur.leftPct;
                const widthPct = isSameImg ? interpolate(moveSpring, [0, 1], [prev.widthPct, cur.widthPct]) : cur.widthPct;
                const heightPct = isSameImg ? interpolate(moveSpring, [0, 1], [prev.heightPct, cur.heightPct]) : cur.heightPct;
                const pulse = 1 + Math.sin(frame * 0.16) * 0.015;
                const boxColor = cur.accent ? accentMap[cur.accent].main : theme.colors.danger;

                // Optional animated toggle-OFF click inside current focusStep
                const toggleF = cur.clickToggleOffSec !== undefined ? Math.round(cur.clickToggleOffSec * fps) : -1;
                const isToggledOff = toggleF >= 0 && frame >= toggleF;
                const toggleSpring = isToggledOff
                  ? spring({ frame: frame - toggleF, fps, config: { damping: 10, stiffness: 260 } })
                  : 0;
                const showToggleCursor = toggleF >= 0 && frame >= toggleF - 20 && frame <= toggleF + 26;

                // Optional 4-card warning overlay
                const warnF = cur.warningOverlaySec !== undefined ? Math.round(cur.warningOverlaySec * fps) : -1;
                const showWarn = warnF >= 0 && frame >= warnF && (cur.warningOverlayItems?.length ?? 0) > 0;
                const warnPop = showWarn
                  ? spring({ frame: frame - warnF, fps, config: { damping: 13, stiffness: 190 } })
                  : 0;

                return (
                  <>
                    {steps.map((st, idx) => (
                      <React.Fragment key={`fs-sfx-${idx}`}>
                        {idx > 0 && (
                          <Sequence from={Math.round(st.startSec * fps)} durationInFrames={14}>
                            <Audio src={staticFile('sfx/pop.mp3')} volume={0.28} />
                          </Sequence>
                        )}
                        {st.clickToggleOffSec !== undefined && (
                          <Sequence from={Math.round(st.clickToggleOffSec * fps)} durationInFrames={16}>
                            <Audio src={staticFile('sfx/pop.mp3')} volume={0.32} />
                          </Sequence>
                        )}
                        {st.warningOverlaySec !== undefined && (
                          <Sequence from={Math.round(st.warningOverlaySec * fps)} durationInFrames={20}>
                            <Audio src={staticFile('sfx/ding.mp3')} volume={0.28} />
                          </Sequence>
                        )}
                      </React.Fragment>
                    ))}

                    {!showWarn && (
                      <div
                        style={{
                          position: 'absolute',
                          top: `${topPct}%`,
                          left: `${leftPct}%`,
                          width: `${widthPct}%`,
                          height: `${heightPct}%`,
                          border: `4px solid ${isToggledOff ? '#059669' : boxColor}`,
                          borderRadius: 14,
                          backgroundColor: isToggledOff
                            ? 'rgba(5, 150, 105, 0.12)'
                            : 'rgba(225, 29, 72, 0.10)',
                          transform: `scale(${pulse})`,
                          boxShadow: isToggledOff
                            ? '0 0 0 3px rgba(255,255,255,0.95), 0 6px 18px rgba(5,150,105,0.35)'
                            : '0 0 0 3px rgba(255,255,255,0.95), 0 6px 18px rgba(225,29,72,0.35)',
                          pointerEvents: 'none',
                        }}
                      >
                        <div
                          style={{
                            position: 'absolute',
                            ...(topPct < 10 ? { bottom: -32 } : { top: -30 }),
                            ...(leftPct >= 55 ? { right: 2 } : { left: 6 }),
                            backgroundColor: isToggledOff ? '#059669' : boxColor,
                            color: '#FFFFFF',
                            fontSize: 15,
                            fontWeight: 900,
                            padding: '3px 12px',
                            borderRadius: 999,
                            whiteSpace: 'nowrap',
                            boxShadow: '2px 2px 0px #0F172A',
                          }}
                        >
                          {isToggledOff
                            ? `✅ ${cur.toggleOffBadge ?? '已成功關閉！'}`
                            : `${topPct < 10 ? '☝️' : '👇'} ${cur.label}`}
                        </div>

                        {/* Simulated Gray OFF Toggle Overlay right over the blue switch */}
                        {isToggledOff && (
                          <div
                            style={{
                              position: 'absolute',
                              right: 10,
                              top: '50%',
                              marginTop: -13,
                              width: 48,
                              height: 26,
                              borderRadius: 999,
                              backgroundColor: '#94A3B8',
                              border: '2px solid #475569',
                              display: 'flex',
                              alignItems: 'center',
                              padding: 3,
                              transform: `scale(${interpolate(toggleSpring, [0, 1], [1.25, 1])})`,
                            }}
                          >
                            <div
                              style={{
                                width: 18,
                                height: 18,
                                borderRadius: 999,
                                backgroundColor: '#FFFFFF',
                                boxShadow: '0 1px 3px rgba(0,0,0,0.35)',
                              }}
                            />
                          </div>
                        )}

                        {/* Animated Cursor Clicking the Toggle */}
                        {showToggleCursor && (
                          <div
                            style={{
                              position: 'absolute',
                              right: 12,
                              top: '48%',
                              fontSize: 38,
                              transform: `translate(${interpolate(frame, [toggleF - 20, toggleF], [36, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })}px, ${interpolate(frame, [toggleF - 20, toggleF], [30, 0], { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' })}px) scale(${1 - Math.sin(toggleSpring * Math.PI) * 0.25})`,
                              filter: 'drop-shadow(2px 4px 4px rgba(0,0,0,0.45))',
                            }}
                          >
                            👆
                          </div>
                        )}
                      </div>
                    )}

                    {/* Animated 4-Card Warning Shield Overlay */}
                    {showWarn && (
                      <div
                        style={{
                          position: 'absolute',
                          inset: '8% 6%',
                          backgroundColor: 'rgba(15, 23, 42, 0.96)',
                          border: `4px solid ${theme.colors.danger}`,
                          borderRadius: 22,
                          boxShadow: '8px 8px 0px rgba(0,0,0,0.5)',
                          padding: '20px 22px',
                          display: 'flex',
                          flexDirection: 'column',
                          justifyContent: 'center',
                          gap: 14,
                          opacity: Math.min(1, warnPop * 1.4),
                          transform: `scale(${interpolate(warnPop, [0, 1], [0.9, 1])})`,
                          zIndex: 15,
                        }}
                      >
                        <div style={{ fontSize: 23, fontWeight: 900, color: theme.colors.popYellow, textAlign: 'center' }}>
                          🛡️ {cur.warningOverlayTitle ?? '絕不交給 AI 的高危資料紅線'}
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 12 }}>
                          {(cur.warningOverlayItems ?? []).map((item, idx) => {
                            const itemPop = spring({
                              frame: Math.max(0, frame - warnF - idx * 8),
                              fps,
                              config: { damping: 11, stiffness: 220 },
                            });
                            return (
                              <div
                                key={idx}
                                style={{
                                  opacity: Math.min(1, itemPop * 1.4),
                                  transform: `translateY(${interpolate(itemPop, [0, 1], [16, 0])}px)`,
                                  backgroundColor: 'rgba(225, 29, 72, 0.18)',
                                  border: `2.5px solid ${theme.colors.danger}`,
                                  borderRadius: 14,
                                  padding: '12px 14px',
                                  color: '#FFFFFF',
                                  fontSize: 18,
                                  fontWeight: 900,
                                  lineHeight: 1.35,
                                }}
                              >
                                {item}
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}
                  </>
                );
              })() : data.focusBox && (() => {
                const boxPop = spring({
                  frame: Math.max(0, frame - 20),
                  fps,
                  config: { damping: 11, stiffness: 200 },
                });
                const pulse = 1 + Math.sin(frame * 0.16) * 0.015;
                return (
                  <div
                    style={{
                      position: 'absolute',
                      top: `${data.focusBox.topPct}%`,
                      left: `${data.focusBox.leftPct}%`,
                      width: `${data.focusBox.widthPct}%`,
                      height: `${data.focusBox.heightPct}%`,
                      border: `4px solid ${theme.colors.danger}`,
                      borderRadius: 14,
                      backgroundColor: 'rgba(225, 29, 72, 0.10)',
                      transform: `scale(${interpolate(boxPop, [0, 1], [1.12, 1]) * pulse})`,
                      opacity: Math.min(1, boxPop * 1.5),
                      boxShadow: '0 0 0 3px rgba(255,255,255,0.9), 0 6px 18px rgba(225,29,72,0.35)',
                      pointerEvents: 'none',
                    }}
                  >
                    <div
                      style={{
                        position: 'absolute',
                        ...(data.focusBox.topPct < 10 ? { bottom: -32 } : { top: -30 }),
                        ...(data.focusBox.leftPct >= 55 ? { right: 2 } : { left: 6 }),
                        backgroundColor: theme.colors.danger,
                        color: '#FFFFFF',
                        fontSize: 15,
                        fontWeight: 900,
                        padding: '3px 12px',
                        borderRadius: 999,
                        whiteSpace: 'nowrap',
                        boxShadow: '2px 2px 0px #0F172A',
                      }}
                    >
                      {data.focusBox.topPct < 10 ? '☝️' : '👇'} {data.focusBox.label}
                    </div>
                  </div>
                );
              })()}

              {/* Dynamic 3-Phase Mini-Animation Story for S03 (Anti-Fake App Store -> 3-Platform Sync -> Taiwan Unlock) */}
              {data.motionStory === 'download-compare' && (() => {
                const phase1End = Math.round(15.5 * fps);
                const phase2End = Math.round(22.0 * fps);
                const fakeSlamF = Math.round(3.5 * fps);
                const realPickF = Math.round(9.5 * fps);

                const fakeSlam = frame >= fakeSlamF ? spring({ frame: frame - fakeSlamF, fps, config: { damping: 9, stiffness: 260 } }) : 0;
                const realPick = frame >= realPickF ? spring({ frame: frame - realPickF, fps, config: { damping: 10, stiffness: 230 } }) : 0;
                const p2Pop = frame >= phase1End ? spring({ frame: frame - phase1End, fps, config: { damping: 13, stiffness: 190 } }) : 0;
                const p3Pop = frame >= phase2End ? spring({ frame: frame - phase2End, fps, config: { damping: 11, stiffness: 210 } }) : 0;

                return (
                  <>
                    <Sequence from={fakeSlamF} durationInFrames={14}>
                      <Audio src={staticFile('sfx/pop.mp3')} volume={0.28} />
                    </Sequence>
                    <Sequence from={realPickF} durationInFrames={18}>
                      <Audio src={staticFile('sfx/ding.mp3')} volume={0.28} />
                    </Sequence>
                    <Sequence from={phase1End} durationInFrames={14}>
                      <Audio src={staticFile('sfx/pop.mp3')} volume={0.24} />
                    </Sequence>
                    <Sequence from={phase2End} durationInFrames={18}>
                      <Audio src={staticFile('sfx/ding.mp3')} volume={0.26} />
                    </Sequence>

                    {/* Phase 1 (0 - 15.5s): Animated App Store Anti-Copycat Comparison */}
                    {frame < phase1End && (
                      <div
                        style={{
                          position: 'absolute',
                          inset: '6% 5%',
                          backgroundColor: 'rgba(15, 23, 42, 0.94)',
                          border: `3.5px solid ${theme.colors.popYellow}`,
                          borderRadius: 22,
                          padding: '18px 20px',
                          display: 'flex',
                          flexDirection: 'column',
                          justifyContent: 'center',
                          gap: 14,
                          zIndex: 12,
                        }}
                      >
                        <div style={{ fontSize: 20, fontWeight: 900, color: theme.colors.popYellow, textAlign: 'center' }}>
                          🔍 App Store / Google Play 搜尋防山寨對照
                        </div>
                        {/* Fake App Card */}
                        <div
                          style={{
                            position: 'relative',
                            backgroundColor: '#1E293B',
                            border: '3px solid #E11D48',
                            borderRadius: 16,
                            padding: '14px 18px',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            opacity: frame >= fakeSlamF ? 0.65 : 1,
                          }}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                            <div style={{ width: 52, height: 52, borderRadius: 14, backgroundColor: '#475569', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 28 }}>
                              ⚠️
                            </div>
                            <div>
                              <div style={{ fontSize: 20, fontWeight: 900, color: '#F8FAFC' }}>Muse AI Chat Pro（山寨範例）</div>
                              <div style={{ fontSize: 15, fontWeight: 700, color: '#FDA4AF' }}>開發者：Unknown Studio · 每週扣款 NT$290</div>
                            </div>
                          </div>
                          {frame >= fakeSlamF && (
                            <div
                              style={{
                                transform: `scale(${interpolate(fakeSlam, [0, 1], [2.2, 1])}) rotate(-8deg)`,
                                backgroundColor: '#E11D48',
                                color: '#FFFFFF',
                                border: '3px solid #FFFFFF',
                                borderRadius: 12,
                                padding: '6px 14px',
                                fontSize: 18,
                                fontWeight: 900,
                              }}
                            >
                              ✕ 千萬別載！
                            </div>
                          )}
                        </div>

                        {/* Official Meta Muse Card */}
                        <div
                          style={{
                            position: 'relative',
                            backgroundColor: '#ECFDF5',
                            border: '4px solid #059669',
                            borderRadius: 16,
                            padding: '16px 18px',
                            display: 'flex',
                            alignItems: 'center',
                            justifyContent: 'space-between',
                            transform: `scale(${frame >= realPickF ? 1 + realPick * 0.03 : 1})`,
                            boxShadow: frame >= realPickF ? '0 0 22px rgba(16, 185, 129, 0.55)' : 'none',
                          }}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                            <div style={{ width: 56, height: 56, borderRadius: 14, background: 'linear-gradient(135deg, #2563EB, #06B6D4)', display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: 28 }}>
                              ✨
                            </div>
                            <div>
                              <div style={{ fontSize: 22, fontWeight: 900, color: '#0F172A' }}>Muse from Meta</div>
                              <div style={{ fontSize: 16, fontWeight: 900, color: '#059669' }}>✓ 開發者：Meta Platforms, Inc.（免費）</div>
                            </div>
                          </div>
                          <div
                            style={{
                              position: 'relative',
                              backgroundColor: '#2563EB',
                              color: '#FFFFFF',
                              borderRadius: 999,
                              padding: '8px 22px',
                              fontSize: 18,
                              fontWeight: 900,
                            }}
                          >
                            取得 GET
                            {frame >= realPickF && (
                              <span style={{ position: 'absolute', right: -6, bottom: -26, fontSize: 36 }}>👆</span>
                            )}
                          </div>
                        </div>
                      </div>
                    )}

                    {/* Phase 2 (15.5 - 22.0s): Animated 3-Platform Cloud Sync */}
                    {frame >= phase1End && frame < phase2End && (
                      <div
                        style={{
                          position: 'absolute',
                          inset: '8% 5%',
                          backgroundColor: 'rgba(15, 23, 42, 0.94)',
                          border: `3.5px solid ${theme.colors.primary}`,
                          borderRadius: 22,
                          padding: '20px 22px',
                          display: 'flex',
                          flexDirection: 'column',
                          justifyContent: 'center',
                          gap: 18,
                          opacity: Math.min(1, p2Pop * 1.4),
                          transform: `scale(${interpolate(p2Pop, [0, 1], [0.92, 1])})`,
                          zIndex: 12,
                        }}
                      >
                        <div style={{ fontSize: 21, fontWeight: 900, color: theme.colors.popYellow, textAlign: 'center' }}>
                          ☁️ 電腦＆手機 3 種入口 · 任務全自動雲端同步
                        </div>
                        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 14 }}>
                          {[
                            { icon: '🌐', title: 'muse.ai', sub: '免安裝網頁版' },
                            { icon: '🧩', title: 'Chrome 側邊欄', sub: '邊逛網頁邊叫它' },
                            { icon: '💻', title: 'Mac 桌面版', sub: '常駐快速喚出' },
                          ].map((p, i) => {
                            const bob = Math.sin(frame * 0.14 + i * 1.5) * 5;
                            return (
                              <div
                                key={i}
                                style={{
                                  transform: `translateY(${bob}px)`,
                                  backgroundColor: '#1E293B',
                                  border: '3px solid #38BDF8',
                                  borderRadius: 16,
                                  padding: '18px 12px',
                                  textAlign: 'center',
                                  display: 'flex',
                                  flexDirection: 'column',
                                  gap: 6,
                                }}
                              >
                                <div style={{ fontSize: 36 }}>{p.icon}</div>
                                <div style={{ fontSize: 19, fontWeight: 900, color: '#FFFFFF' }}>{p.title}</div>
                                <div style={{ fontSize: 14, fontWeight: 700, color: '#94A3B8' }}>{p.sub}</div>
                              </div>
                            );
                          })}
                        </div>
                      </div>
                    )}

                    {/* Phase 3 (22.0s+): Real Meta Visual + Animated Taiwan Free Unlock Banner */}
                    {frame >= phase2End && (
                      <div
                        style={{
                          position: 'absolute',
                          left: '6%',
                          right: '6%',
                          bottom: '8%',
                          backgroundColor: 'rgba(6, 78, 59, 0.95)',
                          border: '3.5px solid #34D399',
                          borderRadius: 18,
                          padding: '14px 18px',
                          color: '#FFFFFF',
                          opacity: Math.min(1, p3Pop * 1.4),
                          transform: `translateY(${interpolate(p3Pop, [0, 1], [20, 0])}px)`,
                          boxShadow: '6px 6px 0px rgba(0,0,0,0.45)',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'space-between',
                          gap: 12,
                          zIndex: 12,
                        }}
                      >
                        <div>
                          <div style={{ fontSize: 20, fontWeight: 900, color: '#6EE7B7' }}>
                            🇹🇼 台灣 12/10 已全面開放！
                          </div>
                          <div style={{ fontSize: 16, fontWeight: 700 }}>
                            免 VPN · 免排隊 · 18+ 用 FB / IG Meta 帳號免費登入
                          </div>
                        </div>
                        <div style={{ backgroundColor: '#10B981', borderRadius: 999, padding: '6px 14px', fontSize: 16, fontWeight: 900, whiteSpace: 'nowrap' }}>
                          ✓ 免費開通
                        </div>
                      </div>
                    )}
                  </>
                );
              })()}

              {/* Dynamic Soul Personality Preview Overlay (Phase A of S04) */}
              {data.soulPreview && (() => {
                const sp = data.soulPreview;
                const startF = Math.round(sp.startSec * fps);
                const endF = Math.round(sp.endSec * fps);
                const fadeOut = interpolate(frame, [endF - 12, endF], [1, 0], {
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                });
                const enterPop = spring({
                  frame: Math.max(0, frame - startF),
                  fps,
                  config: { damping: 13, stiffness: 190 },
                });
                const visible = frame >= startF && frame <= endF + 2;
                return (
                  <>
                    {sp.chips.map((c, idx) => (
                      <Sequence key={`soul-sfx-${idx}`} from={Math.round(c.appearSec * fps)} durationInFrames={14}>
                        <Audio src={staticFile('sfx/pop.mp3')} volume={0.25} />
                      </Sequence>
                    ))}
                    {visible && (
                      <div
                        style={{
                          position: 'absolute',
                          left: '17%',
                          right: '4%',
                          top: '20%',
                          bottom: '8%',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          opacity: Math.min(1, enterPop * 1.4) * fadeOut,
                          transform: `translateY(${interpolate(enterPop, [0, 1], [24, 0])}px) scale(${interpolate(enterPop, [0, 1], [0.94, 1])})`,
                          pointerEvents: 'none',
                        }}
                      >
                        <div
                          style={{
                            width: '92%',
                            backgroundColor: 'rgba(255, 255, 255, 0.97)',
                            border: `3.5px solid ${theme.colors.border}`,
                            borderRadius: 22,
                            boxShadow: '6px 6px 0px #0F172A',
                            padding: '22px 24px',
                            display: 'flex',
                            flexDirection: 'column',
                            gap: 14,
                          }}
                        >
                          <div style={{ display: 'flex', alignItems: 'center', gap: 14 }}>
                            <div
                              style={{
                                width: 56,
                                height: 56,
                                borderRadius: 16,
                                background: 'linear-gradient(135deg, #2563EB, #7C3AED)',
                                border: `3px solid ${theme.colors.border}`,
                                display: 'flex',
                                alignItems: 'center',
                                justifyContent: 'center',
                                fontSize: 30,
                              }}
                            >
                              🤖
                            </div>
                            <div style={{ display: 'flex', flexDirection: 'column', gap: 2 }}>
                              <div style={{ fontSize: 23, fontWeight: 900, color: theme.colors.ink }}>
                                {sp.title}
                              </div>
                              <div style={{ fontSize: 16, fontWeight: 700, color: theme.colors.textSecondary }}>
                                {sp.subtitle}
                              </div>
                            </div>
                          </div>
                          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 10, marginTop: 4 }}>
                            {sp.chips.map((chip, idx) => {
                              const chipF = Math.round(chip.appearSec * fps);
                              const chipPop =
                                frame >= chipF
                                  ? spring({ frame: frame - chipF, fps, config: { damping: 10, stiffness: 240 } })
                                  : 0;
                              const chipAccent = accentMap[chip.accent];
                              return (
                                <div
                                  key={idx}
                                  style={{
                                    opacity: Math.min(1, chipPop * 1.5),
                                    transform: `scale(${interpolate(chipPop, [0, 1], [0.75, 1])})`,
                                    backgroundColor: chipAccent.soft,
                                    border: `2.5px solid ${chipAccent.main}`,
                                    color: theme.colors.ink,
                                    borderRadius: 999,
                                    padding: '8px 16px',
                                    fontSize: 18,
                                    fontWeight: 900,
                                    boxShadow: '2px 2px 0px #0F172A',
                                  }}
                                >
                                  ✓ {chip.label}
                                </div>
                              );
                            })}
                          </div>
                        </div>
                      </div>
                    )}
                  </>
                );
              })()}

              {/* Dynamic Animated Folder Creation & Selection Choreography (Phase B-C of S04) */}
              {data.animatedFolders && (() => {
                const af = data.animatedFolders;
                const clickF = Math.round(af.clickButtonSec * fps);
                const firstFolderF = Math.round((af.folders[0]?.appearSec ?? af.clickButtonSec + 2) * fps);
                const selectIdx = af.selectFolderIndex ?? 0;
                const selectF = Math.round((af.selectSec ?? 33.5) * fps);

                // Animated cursor clicking the real "+ 建立空間" button at top-right
                const showClickCursor = frame >= clickF - 24 && frame <= clickF + 26;
                const cursorTravel = interpolate(frame, [clickF - 24, clickF - 2], [0, 1], {
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                });
                const cursorClickBounce =
                  frame >= clickF
                    ? spring({ frame: frame - clickF, fps, config: { damping: 9, stiffness: 280 } })
                    : 0;
                const rippleScale = interpolate(frame, [clickF, clickF + 20], [0.5, 2.2], {
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                });
                const rippleOpacity = interpolate(frame, [clickF, clickF + 20], [0.85, 0], {
                  extrapolateLeft: 'clamp',
                  extrapolateRight: 'clamp',
                });

                const panelEnter = spring({
                  frame: Math.max(0, frame - (clickF + 8)),
                  fps,
                  config: { damping: 14, stiffness: 185 },
                });

                const showWorkspace = frame >= clickF + 6;
                const selectActive = frame >= selectF;
                const selectPop = selectActive
                  ? spring({ frame: frame - selectF, fps, config: { damping: 10, stiffness: 240 } })
                  : 0;

                return (
                  <>
                    <Sequence from={clickF} durationInFrames={14}>
                      <Audio src={staticFile('sfx/pop.mp3')} volume={0.32} />
                    </Sequence>
                    {af.folders.map((folder, idx) => (
                      <Sequence key={`folder-sfx-${idx}`} from={Math.round(folder.appearSec * fps)} durationInFrames={14}>
                        <Audio src={staticFile('sfx/pop.mp3')} volume={0.3} />
                      </Sequence>
                    ))}
                    <Sequence from={selectF} durationInFrames={24}>
                      <Audio src={staticFile('sfx/ding.mp3')} volume={0.32} />
                    </Sequence>

                    {/* Click Ripple + Cursor on "+ 建立空間" button */}
                    {showClickCursor && (
                      <>
                        {frame >= clickF && (
                          <div
                            style={{
                              position: 'absolute',
                              top: '8%',
                              left: '92%',
                              width: 44,
                              height: 44,
                              marginLeft: -22,
                              marginTop: -22,
                              borderRadius: 999,
                              border: `4px solid ${theme.colors.primary}`,
                              transform: `scale(${rippleScale})`,
                              opacity: rippleOpacity,
                              pointerEvents: 'none',
                            }}
                          />
                        )}
                        <div
                          style={{
                            position: 'absolute',
                            top: `${interpolate(cursorTravel, [0, 1], [34, 8])}%`,
                            left: `${interpolate(cursorTravel, [0, 1], [68, 91])}%`,
                            fontSize: 40,
                            transform: `scale(${1 - Math.sin(cursorClickBounce * Math.PI) * 0.22})`,
                            filter: 'drop-shadow(2px 4px 4px rgba(0,0,0,0.4))',
                            pointerEvents: 'none',
                            zIndex: 20,
                          }}
                        >
                          👆
                        </div>
                      </>
                    )}

                    {/* Animated 3-Folder Workspace Overlay right inside Muse's empty "空間" area */}
                    {showWorkspace && (
                      <div
                        style={{
                          position: 'absolute',
                          left: '16%',
                          right: '2.5%',
                          top: '17%',
                          bottom: '3.5%',
                          backgroundColor: 'rgba(248, 250, 252, 0.97)',
                          border: `3px solid ${theme.colors.border}`,
                          borderRadius: 18,
                          boxShadow: '5px 5px 0px #0F172A',
                          padding: '14px 16px',
                          display: 'flex',
                          flexDirection: 'column',
                          justifyContent: 'space-between',
                          gap: 10,
                          opacity: Math.min(1, panelEnter * 1.4),
                          transform: `translateY(${interpolate(panelEnter, [0, 1], [16, 0])}px)`,
                          pointerEvents: 'none',
                          zIndex: 10,
                        }}
                      >
                        {/* Workspace Sub-header */}
                        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                          <div style={{ fontSize: 18, fontWeight: 900, color: theme.colors.ink }}>
                            📂 {af.heading}
                          </div>
                          <div
                            style={{
                              backgroundColor: theme.colors.primary,
                              color: '#FFFFFF',
                              fontSize: 13,
                              fontWeight: 900,
                              padding: '3px 10px',
                              borderRadius: 999,
                            }}
                          >
                            {frame < firstFolderF
                              ? '✨ 準備建立 3 個分類資料夾...'
                              : `已建立 ${af.folders.filter((f) => frame >= Math.round(f.appearSec * fps)).length} / ${af.folders.length} 個空間`}
                          </div>
                        </div>

                        {/* Folder Cards Row (or creation teaser before first folder pops) */}
                        {frame < firstFolderF ? (
                          <div
                            style={{
                              flex: 1,
                              display: 'flex',
                              flexDirection: 'column',
                              alignItems: 'center',
                              justifyContent: 'center',
                              gap: 10,
                              backgroundColor: '#FFFFFF',
                              border: '2.5px dashed #94A3B8',
                              borderRadius: 14,
                              padding: 16,
                            }}
                          >
                            <div style={{ fontSize: 34 }}>🗂️</div>
                            <div style={{ fontSize: 19, fontWeight: 900, color: theme.colors.ink }}>
                              把「上班・比價・旅遊」分成獨立資料夾
                            </div>
                            <div style={{ fontSize: 15, fontWeight: 700, color: theme.colors.textSecondary }}>
                              不要再把所有問題塞在同一個聊天室！馬上建立 3 大空間 ➜
                            </div>
                          </div>
                        ) : (
                          <div
                            style={{
                              flex: 1,
                              display: 'grid',
                              gridTemplateColumns: `repeat(${af.folders.length}, 1fr)`,
                              gap: 12,
                              alignItems: 'stretch',
                            }}
                          >
                            {af.folders.map((folder, idx) => {
                              const fStart = Math.round(folder.appearSec * fps);
                              const fPop =
                                frame >= fStart
                                  ? spring({ frame: frame - fStart, fps, config: { damping: 11, stiffness: 210 } })
                                  : 0;
                              const fAccent = accentMap[folder.accent];
                              const isSelected = selectActive && idx === selectIdx;
                              const floatY = frame >= fStart ? Math.sin((frame - fStart) * 0.08 + idx) * 2.5 : 0;

                              return (
                                <div
                                  key={idx}
                                  style={{
                                    opacity: Math.min(1, fPop * 1.5),
                                    transform: `translateY(${interpolate(fPop, [0, 1], [32, 0]) + floatY - (isSelected ? 5 : 0)}px) scale(${interpolate(fPop, [0, 1], [0.82, 1]) * (isSelected ? 1 + selectPop * 0.04 : 1)})`,
                                    display: 'flex',
                                    flexDirection: 'column',
                                    position: 'relative',
                                  }}
                                >
                                  {/* Tactile Folder Tab */}
                                  <div
                                    style={{
                                      width: '48%',
                                      height: 14,
                                      backgroundColor: fAccent.main,
                                      borderTop: `2.5px solid ${theme.colors.border}`,
                                      borderLeft: `2.5px solid ${theme.colors.border}`,
                                      borderRight: `2.5px solid ${theme.colors.border}`,
                                      borderTopLeftRadius: 10,
                                      borderTopRightRadius: 10,
                                      marginLeft: 6,
                                    }}
                                  />
                                  {/* Folder Body */}
                                  <div
                                    style={{
                                      flex: 1,
                                      backgroundColor: isSelected ? fAccent.soft : '#FFFFFF',
                                      border: `3px solid ${isSelected ? fAccent.main : theme.colors.border}`,
                                      borderRadius: 14,
                                      borderTopLeftRadius: 4,
                                      boxShadow: isSelected
                                        ? `0 0 0 3px ${fAccent.main}44, 4px 6px 0px #0F172A`
                                        : '3px 3px 0px #0F172A',
                                      padding: '12px 12px',
                                      display: 'flex',
                                      flexDirection: 'column',
                                      justifyContent: 'space-between',
                                      gap: 8,
                                    }}
                                  >
                                    <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
                                        <span style={{ fontSize: 30 }}>{folder.icon}</span>
                                        <span
                                          style={{
                                            fontSize: 12,
                                            fontWeight: 900,
                                            color: '#FFFFFF',
                                            backgroundColor: fAccent.main,
                                            padding: '2px 8px',
                                            borderRadius: 999,
                                          }}
                                        >
                                          空間 0{idx + 1}
                                        </span>
                                      </div>
                                      <div style={{ fontSize: 19, fontWeight: 900, color: theme.colors.ink }}>
                                        {folder.name}
                                      </div>
                                      <div
                                        style={{
                                          fontSize: 14,
                                          fontWeight: 700,
                                          color: theme.colors.textSecondary,
                                          lineHeight: 1.35,
                                        }}
                                      >
                                        {folder.desc}
                                      </div>
                                    </div>
                                    <div
                                      style={{
                                        backgroundColor: isSelected ? fAccent.main : fAccent.soft,
                                        color: isSelected ? '#FFFFFF' : theme.colors.ink,
                                        border: `2px solid ${fAccent.main}`,
                                        borderRadius: 8,
                                        padding: '4px 8px',
                                        fontSize: 13,
                                        fontWeight: 900,
                                        textAlign: 'center',
                                      }}
                                    >
                                      {isSelected ? '✓ 已點開查看' : folder.badge}
                                    </div>
                                  </div>

                                  {/* Animated pointer clicking selected folder */}
                                  {isSelected && frame <= selectF + 75 && (
                                    <div
                                      style={{
                                        position: 'absolute',
                                        right: 6,
                                        bottom: -10,
                                        fontSize: 34,
                                        transform: `scale(${1 - Math.sin(selectPop * Math.PI) * 0.2})`,
                                        filter: 'drop-shadow(2px 4px 4px rgba(0,0,0,0.45))',
                                      }}
                                    >
                                      👆
                                    </div>
                                  )}
                                </div>
                              );
                            })}
                          </div>
                        )}

                        {/* Completion Toast when folder selected */}
                        {af.doneBanner && selectActive && (
                          <div
                            style={{
                              opacity: Math.min(1, selectPop * 1.4),
                              transform: `translateY(${interpolate(selectPop, [0, 1], [10, 0])}px)`,
                              backgroundColor: '#059669',
                              color: '#FFFFFF',
                              border: `2.5px solid ${theme.colors.border}`,
                              borderRadius: 10,
                              padding: '7px 14px',
                              fontSize: 16,
                              fontWeight: 900,
                              textAlign: 'center',
                            }}
                          >
                            ✨ {af.doneBanner}
                          </div>
                        )}
                      </div>
                    )}
                  </>
                );
              })()}
            </div>
            {data.calloutBanner && (
              <div
                style={{
                  margin: '0 14px 14px',
                  backgroundColor: 'rgba(15, 23, 42, 0.95)',
                  color: theme.colors.popYellow,
                  border: `3px solid ${theme.colors.popYellow}`,
                  borderRadius: 14,
                  padding: '10px 16px',
                  fontSize: 19,
                  fontWeight: 900,
                }}
              >
                🎯 {data.calloutBanner}
              </div>
            )}
          </div>
        ) : (
          <div
            style={{
              flex: 1,
              padding: '20px 22px',
              backgroundColor: '#F8FAFC',
              display: 'flex',
              flexDirection: 'column',
              justifyContent: 'center',
              gap: 14,
              position: 'relative',
            }}
          >
            {uiRows.map((row, idx) => {
              const clickAt = clickFrames[idx];
              const isClicked = row.highlighted ? frame >= clickAt : true;
              const clickBounce =
                row.highlighted && frame >= clickAt
                  ? spring({ frame: frame - clickAt, fps, config: { damping: 10, stiffness: 260 } })
                  : 0;
              const rowPop = spring({
                frame: Math.max(0, frame - idx * 14 - 6),
                fps,
                config: { damping: 14, stiffness: 185 },
              });
              const accent = accentMap[row.accent];
              const showCursor = row.highlighted && frame >= clickAt - 18 && frame <= clickAt + 18;

              return (
                <React.Fragment key={idx}>
                  {row.highlighted && (
                    <Sequence from={clickAt} durationInFrames={14}>
                      <Audio src={staticFile('sfx/pop.mp3')} volume={0.28} />
                    </Sequence>
                  )}
                  <div
                    style={{
                      opacity: Math.min(1, rowPop * 1.4),
                      transform: `scale(${interpolate(rowPop, [0, 1], [0.95, 1]) + Math.sin(clickBounce * Math.PI) * 0.03})`,
                      backgroundColor: isClicked && row.highlighted ? accent.soft : '#FFFFFF',
                      border: `3px solid ${isClicked && row.highlighted ? accent.main : '#CBD5E1'}`,
                      borderRadius: 16,
                      padding: '14px 18px',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                      gap: 12,
                      boxShadow: isClicked && row.highlighted ? '4px 4px 0px #0F172A' : 'none',
                      position: 'relative',
                    }}
                  >
                    <div style={{ display: 'flex', flexDirection: 'column', gap: 3 }}>
                      <div style={{ fontSize: 21, fontWeight: 900, color: theme.colors.ink }}>
                        {row.label}
                      </div>
                      <div style={{ fontSize: 16, fontWeight: 600, color: theme.colors.textSecondary }}>
                        {row.sub}
                      </div>
                    </div>
                    <div
                      style={{
                        backgroundColor: isClicked && row.highlighted ? accent.main : '#E2E8F0',
                        color: isClicked && row.highlighted ? '#FFFFFF' : '#475569',
                        border: `2.5px solid ${theme.colors.border}`,
                        borderRadius: 999,
                        padding: '6px 16px',
                        fontSize: 17,
                        fontWeight: 900,
                        whiteSpace: 'nowrap',
                        position: 'relative',
                      }}
                    >
                      {isClicked ? row.toggleText : (row.beforeToggleText ?? '預設開啟 · 點此切換')}
                      {showCursor && (
                        <span
                          style={{
                            position: 'absolute',
                            right: -6,
                            bottom: -24,
                            fontSize: 34,
                            filter: 'drop-shadow(2px 4px 3px rgba(0,0,0,0.45))',
                          }}
                        >
                          👆
                        </span>
                      )}
                    </div>
                  </div>
                </React.Fragment>
              );
            })}
            {data.calloutBanner && (
              <div
                style={{
                  marginTop: 4,
                  backgroundColor: '#FEF3C7',
                  color: '#92400E',
                  border: '2.5px solid #F59E0B',
                  borderRadius: 12,
                  padding: '10px 16px',
                  fontSize: 18,
                  fontWeight: 800,
                }}
              >
                ⚠️ {data.calloutBanner}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Right: Action Steps + Optional Copyable Prompt */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: 13, justifyContent: 'center' }}>
        {data.steps.map((s, idx) => {
          const stepPop = spring({
            frame: Math.max(0, frame - idx * 24 - 8),
            fps,
            config: { damping: 14, stiffness: 180 },
          });
          const accent = accentMap[s.accent];
          const isActiveStep = idx === activeStepIdx && frame > 25;
          const activePulse = isActiveStep ? 1 + Math.sin(frame * 0.12) * 0.008 : 1;
          return (
            <div
              key={idx}
              style={{
                opacity: Math.min(1, stepPop * 1.4),
                transform: `translateX(${interpolate(stepPop, [0, 1], [30, 0])}px) scale(${isActiveStep ? 1.02 * activePulse : 1})`,
                backgroundColor: isActiveStep ? accent.soft : '#FFFFFF',
                border: `3.5px solid ${isActiveStep ? accent.main : theme.colors.border}`,
                borderRadius: theme.radius.lg,
                boxShadow: isActiveStep
                  ? `0 0 0 3px ${accent.main}33, ${theme.shadows.cardSm}`
                  : theme.shadows.cardSm,
                padding: '14px 18px',
                display: 'flex',
                alignItems: 'flex-start',
                gap: 14,
              }}
            >
              <div
                style={{
                  backgroundColor: accent.main,
                  color: '#FFFFFF',
                  border: `2.5px solid ${theme.colors.border}`,
                  borderRadius: 12,
                  minWidth: 46,
                  height: 46,
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: 20,
                  fontWeight: 900,
                }}
              >
                {s.num}
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 3, flex: 1 }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: 8 }}>
                  <div style={{ fontSize: 22, fontWeight: 900, color: theme.colors.ink }}>{s.title}</div>
                  {isActiveStep && (
                    <span
                      style={{
                        backgroundColor: accent.main,
                        color: '#FFFFFF',
                        fontSize: 13,
                        fontWeight: 900,
                        padding: '2px 10px',
                        borderRadius: 999,
                        whiteSpace: 'nowrap',
                      }}
                    >
                      ▶ 重點說明
                    </span>
                  )}
                </div>
                <div style={{ fontSize: 18, fontWeight: 600, color: theme.colors.textSecondary, lineHeight: 1.35 }}>
                  {s.detail}
                </div>
              </div>
            </div>
          );
        })}

        {data.promptBox && (
          <div
            style={{
              backgroundColor: theme.colors.ink,
              color: '#FFFFFF',
              border: `3.5px solid ${theme.colors.popYellow}`,
              borderRadius: theme.radius.lg,
              padding: '14px 20px',
              boxShadow: promptHighlight
                ? `0 0 18px rgba(250, 204, 21, 0.45), ${theme.shadows.cardSm}`
                : theme.shadows.cardSm,
              transform: `scale(${promptHighlight ? 1.015 + Math.sin(frame * 0.14) * 0.008 : 1})`,
              display: 'flex',
              flexDirection: 'column',
              gap: 6,
            }}
          >
            <span style={{ fontSize: 16, fontWeight: 900, color: theme.colors.popYellow }}>
              💬 直接照打實戰指令（可截圖存下來）
            </span>
            <span style={{ fontSize: 19, fontWeight: 700, lineHeight: 1.4, color: '#F8FAFC' }}>
              「{data.promptBox}」
            </span>
          </div>
        )}
      </div>
    </div>
  );
};
