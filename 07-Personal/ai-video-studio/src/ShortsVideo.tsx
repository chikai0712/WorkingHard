import React from 'react';
import {
  AbsoluteFill,
  Audio,
  Img,
  Loop,
  OffthreadVideo,
  Sequence,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { theme } from './theme';
import type { CaptionCue, EpisodeConfig, SceneConfig } from './types';

export type ShortsVideoProps = {
  episode: EpisodeConfig;
  shortSceneIds: string[];
  hookHeadline: string;
  ctaFooter: string;
};

const renderShortCaption = (rawText: string): React.ReactNode[] => {
  const cleaned = rawText.replace(/([\u4e00-\u9fff])\([ㄅ-ㄩˊˇˋ˙]+\)/g, '$1');
  const parts = cleaned.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, idx) => {
    if (!part) return null;
    if (part.startsWith('**') && part.endsWith('**')) {
      return (
        <span key={idx} style={{ color: theme.colors.popYellow, fontWeight: 900 }}>
          {part.slice(2, -2)}
        </span>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
};

const extractVisualPath = (scene: SceneConfig): string | null => {
  const d = scene.data as Record<string, unknown>;
  if (typeof d.imagePath === 'string' && d.imagePath) return d.imagePath;
  if (Array.isArray(d.clips) && d.clips.length > 0) {
    const first = d.clips[0] as { imagePath?: string };
    if (typeof first.imagePath === 'string' && first.imagePath) return first.imagePath;
  }
  return null;
};

const extractBulletLines = (scene: SceneConfig): string[] => {
  const d = scene.data as Record<string, unknown>;
  if (Array.isArray(d.clips) && d.clips.length > 0) {
    const labels = (d.clips as Array<{ label?: string }>)
      .map((c) => c.label ?? '')
      .filter(Boolean);
    if (labels.length > 0) return labels.slice(0, 3);
  }
  if (Array.isArray(d.afterBullets)) return (d.afterBullets as string[]).slice(0, 3);
  if (Array.isArray(d.highlights)) {
    return (d.highlights as Array<{ text: string }>).map((h) => h.text).slice(0, 3);
  }
  if (Array.isArray(d.mappingRows)) {
    return (d.mappingRows as Array<{ aiConcept: string; everydayRole: string }>)
      .map((r) => `${r.aiConcept} ➜ ${r.everydayRole}`)
      .slice(0, 3);
  }
  if (Array.isArray(d.sideSteps)) {
    return (d.sideSteps as Array<{ label: string; detail: string }>)
      .map((s) => `${s.label}：${s.detail}`)
      .slice(0, 3);
  }
  if (Array.isArray(d.steps)) {
    return (d.steps as Array<{ title: string; detail: string }>)
      .map((s) => `${s.title}：${s.detail}`)
      .slice(0, 3);
  }
  if (Array.isArray(d.pairs)) {
    return (d.pairs as Array<{ myth: string; fact: string }>)
      .map((p) => `✓ ${p.fact}`)
      .slice(0, 3);
  }
  if (Array.isArray(d.meters)) {
    return (d.meters as Array<{ label: string; scoreText: string }>)
      .map((m) => `${m.label}：${m.scoreText}`)
      .slice(0, 3);
  }
  if (Array.isArray(d.items) && d.items.length > 0) {
    const first = d.items[0] as Record<string, unknown>;
    if (typeof first.realityCheck === 'string') {
      return (d.items as Array<{ category: string; realityCheck: string }>)
        .map((c) => `🧊 ${c.category}：${c.realityCheck}`)
        .slice(0, 3);
    }
    if (typeof first.title === 'string') {
      return (d.items as Array<{ title: string; detail?: string }>)
        .map((c) => (c.detail ? `${c.title}：${c.detail}` : c.title))
        .slice(0, 3);
    }
  }
  if (typeof d.speedupBadge === 'string' && Array.isArray(d.tiers)) {
    const lines = (d.tiers as Array<{ label: string; valueText: string }>)
      .map((t) => `${t.label}：${t.valueText}`)
      .slice(0, 2);
    lines.push(`⚡ ${d.speedupBadge}（${String(d.qualityNote ?? '')}）`);
    return lines;
  }
  if (Array.isArray(d.bubbles)) {
    return (d.bubbles as Array<{ speaker: string; line: string }>)
      .map((b) => `${b.speaker}：${b.line}`)
      .slice(0, 3);
  }
  return [scene.subtitle];
};

export const ShortsVideo: React.FC<ShortsVideoProps> = ({
  episode,
  shortSceneIds,
  hookHeadline,
  ctaFooter,
}) => {
  const globalFrame = useCurrentFrame();
  const { fps, durationInFrames } = useVideoConfig();

  const scenes = episode.scenes.filter((s) => shortSceneIds.includes(s.id));
  let cursor = 0;
  const scheduled = scenes.map((scene) => {
    const startFrame = cursor;
    const frames = Math.round(scene.durationSec * fps);
    cursor += frames;
    return { scene, startFrame, frames };
  });

  const allCaptions: CaptionCue[] = scheduled.flatMap(({ scene, startFrame }) => {
    const offsetSec = startFrame / fps;
    return scene.captions.map((c) => ({
      startSec: offsetSec + c.startSec,
      endSec: offsetSec + c.endSec,
      text: c.text,
      en: c.en,
    }));
  });

  const currentTimeSec = globalFrame / fps;
  const activeCaption = allCaptions.find(
    (c) => currentTimeSec >= c.startSec && currentTimeSec < c.endSec
  );
  const progress = Math.min(1, globalFrame / Math.max(1, durationInFrames));

  return (
    <AbsoluteFill
      style={{
        background: 'linear-gradient(180deg, #0F172A 0%, #1E293B 48%, #0F172A 100%)',
        fontFamily: theme.fonts.sans,
        color: '#FFFFFF',
      }}
    >
      {episode.bgmPath && (
        <Loop durationInFrames={Math.round(90 * fps)}>
          <Audio src={staticFile(episode.bgmPath)} volume={0.09} />
        </Loop>
      )}

      {/* Top Progress Bar */}
      <div style={{ position: 'absolute', top: 0, left: 0, right: 0, height: 10, backgroundColor: '#334155', zIndex: 30 }}>
        <div style={{ width: `${progress * 100}%`, height: '100%', backgroundColor: theme.colors.popYellow }} />
      </div>

      {/* Persistent Giant Hook Banner */}
      <div
        style={{
          position: 'absolute',
          top: 56,
          left: 44,
          right: 44,
          zIndex: 20,
          display: 'flex',
          flexDirection: 'column',
          alignItems: 'center',
          gap: 12,
        }}
      >
        <div
          style={{
            display: 'inline-flex',
            alignItems: 'center',
            gap: 12,
            backgroundColor: '#09122B',
            color: theme.colors.popYellow,
            fontSize: 28,
            fontWeight: 900,
            padding: '8px 28px 8px 16px',
            borderRadius: 999,
            border: `3px solid ${theme.colors.popYellow}`,
          }}
        >
          <Img
            src={staticFile('branding/logo-transparent-1024x1024.png')}
            style={{ width: 44, height: 44, objectFit: 'contain' }}
          />
          <span>{episode.channelName} · 重點快看</span>
        </div>
        <div
          style={{
            fontSize: 50,
            fontWeight: 900,
            textAlign: 'center',
            lineHeight: 1.24,
            whiteSpace: 'pre-line',
            textShadow: '4px 4px 0px #000000',
          }}
        >
          {hookHeadline}
        </div>
      </div>

      {/* Per-Scene Audio + Center Visual Stage */}
      {scheduled.map(({ scene, startFrame, frames }, idx) => {
        const imgPath = extractVisualPath(scene);
        const bullets = extractBulletLines(scene);
        return (
          <Sequence key={scene.id} from={startFrame} durationInFrames={frames}>
            {scene.audioPath && <Audio src={staticFile(scene.audioPath)} />}
            {idx > 0 && episode.transitionSfxPath && (
              <Audio src={staticFile(episode.transitionSfxPath)} volume={0.14} />
            )}
            <ShortSceneCard
              scene={scene}
              imgPath={imgPath}
              bullets={bullets}
              sceneFrames={frames}
            />
          </Sequence>
        );
      })}

      {/* Giant High-Contrast Bilingual Shorts Caption */}
      {activeCaption && (
        <div
          style={{
            position: 'absolute',
            bottom: 245,
            left: 36,
            right: 36,
            zIndex: 25,
            display: 'flex',
            justifyContent: 'center',
          }}
        >
          <div
            style={{
              backgroundColor: 'rgba(15, 23, 42, 0.95)',
              border: `4px solid ${theme.colors.popYellow}`,
              borderRadius: 24,
              padding: '14px 24px',
              textAlign: 'center',
              boxShadow: '8px 8px 0px rgba(0,0,0,0.45)',
              display: 'flex',
              flexDirection: 'column',
              gap: 6,
            }}
          >
            <div style={{ fontSize: 34, fontWeight: 900, lineHeight: 1.32 }}>
              {renderShortCaption(activeCaption.text)}
            </div>
            {activeCaption.en && (
              <div style={{ fontSize: 22, fontWeight: 700, lineHeight: 1.25, color: '#CBD5E1' }}>
                {renderShortCaption(activeCaption.en)}
              </div>
            )}
          </div>
        </div>
      )}

      {/* Bottom CTA Strip (positioned safely above YouTube Shorts mobile UI overlay) */}
      <div
        style={{
          position: 'absolute',
          bottom: 155,
          left: 56,
          right: 56,
          backgroundColor: theme.colors.danger,
          color: '#FFFFFF',
          border: '3.5px solid #FFFFFF',
          borderRadius: 999,
          padding: '14px 28px',
          fontSize: 28,
          fontWeight: 900,
          textAlign: 'center',
          zIndex: 20,
        }}
      >
        {ctaFooter}
      </div>
    </AbsoluteFill>
  );
};

const ShortSceneCard: React.FC<{
  scene: SceneConfig;
  imgPath: string | null;
  bullets: string[];
  sceneFrames: number;
}> = ({ scene, imgPath, bullets, sceneFrames }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const pop = spring({ frame, fps, config: { damping: 14, stiffness: 175 } });
  const scale = interpolate(frame, [0, Math.max(240, sceneFrames)], [1.0, 1.1], {
    extrapolateRight: 'clamp',
  });
  const panX = Math.sin(frame * 0.04) * 14;
  const activeBulletIdx = Math.min(
    Math.max(0, bullets.length - 1),
    Math.floor((frame / Math.max(1, sceneFrames)) * Math.max(1, bullets.length))
  );
  const stampScale = 1 + Math.sin(frame * 0.18) * 0.06;

  // For broll-hook scenes in 9:16 Shorts, dynamically switch video/image along clips!
  const clips = Array.isArray((scene.data as Record<string, unknown>).clips)
    ? ((scene.data as Record<string, unknown>).clips as Array<{
        startSec: number;
        endSec: number;
        videoPath?: string;
        imagePath?: string;
      }>)
    : null;
  const hasVideoClips = Boolean(clips?.some((c) => Boolean(c.videoPath)));
  const localSec = frame / fps;
  const activeClipImg =
    clips?.find((c) => localSec >= c.startSec && localSec < c.endSec)?.imagePath ??
    clips?.[clips.length - 1]?.imagePath ??
    null;
  const displayImgPath = activeClipImg ?? imgPath;
  const showVisualBox = hasVideoClips || Boolean(displayImgPath);

  return (
    <div
      style={{
        position: 'absolute',
        top: 320,
        left: 48,
        right: 48,
        bottom: 485,
        display: 'flex',
        flexDirection: 'column',
        justifyContent: 'center',
        gap: 20,
        opacity: Math.min(1, pop * 1.4),
        transform: `translateY(${interpolate(pop, [0, 1], [24, 0])}px)`,
      }}
    >
      {bullets.map((_, i) =>
        i > 0 ? (
          <Sequence
            key={`short-bullet-sfx-${i}`}
            from={Math.round((sceneFrames / Math.max(1, bullets.length)) * i)}
            durationInFrames={14}
          >
            <Audio src={staticFile('sfx/pop.mp3')} volume={0.22} />
          </Sequence>
        ) : null
      )}

      {showVisualBox && (
        <div
          style={{
            height: 445,
            borderRadius: 28,
            border: '5px solid #FFFFFF',
            overflow: 'hidden',
            boxShadow: '10px 10px 0px #000000',
            backgroundColor: '#0F172A',
            position: 'relative',
          }}
        >
          {hasVideoClips && clips ? (
            clips.map((c, cIdx) => {
              if (!c.videoPath) return null;
              const fromF = Math.max(0, Math.round(c.startSec * fps));
              const durF = Math.max(1, Math.round((c.endSec - c.startSec) * fps));
              return (
                <Sequence key={`short-vid-${cIdx}`} from={fromF} durationInFrames={durF}>
                  <OffthreadVideo
                    src={staticFile(c.videoPath)}
                    muted
                    style={{
                      width: '100%',
                      height: '100%',
                      objectFit: 'cover',
                    }}
                  />
                </Sequence>
              );
            })
          ) : displayImgPath ? (
            <Img
              src={staticFile(displayImgPath)}
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                transform: `scale(${scale}) translateX(${panX}px)`,
              }}
            />
          ) : null}
          {scene.popStamp && (
            <div
              style={{
                position: 'absolute',
                top: 18,
                right: 18,
                transform: `scale(${stampScale}) rotate(4deg)`,
                backgroundColor: theme.colors.danger,
                color: '#FFFFFF',
                border: '3.5px solid #FFFFFF',
                borderRadius: 16,
                padding: '8px 20px',
                fontSize: 28,
                fontWeight: 900,
                boxShadow: '5px 5px 0px #000000',
              }}
            >
              🔥 {scene.popStamp}
            </div>
          )}
        </div>
      )}

      <div
        style={{
          flex: '0 0 auto',
          backgroundColor: '#FFFBF2',
          color: theme.colors.ink,
          borderRadius: 28,
          border: '5px solid #0F172A',
          boxShadow: '10px 10px 0px #000000',
          padding: '22px 26px',
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
          gap: 14,
        }}
      >
        <div style={{ fontSize: 30, fontWeight: 900, color: theme.colors.primary, lineHeight: 1.25 }}>
          {scene.title}
        </div>
        {bullets.map((b, i) => {
          const isActive = i === activeBulletIdx;
          return (
            <div
              key={i}
              style={{
                backgroundColor: isActive ? '#FEF3C7' : '#FFFFFF',
                border: `3.5px solid ${isActive ? '#EA580C' : '#0F172A'}`,
                borderRadius: 16,
                padding: '12px 18px',
                fontSize: 27,
                fontWeight: 900,
                lineHeight: 1.32,
                transform: `scale(${isActive ? 1.025 : 0.99})`,
                boxShadow: isActive ? '4px 4px 0px #EA580C' : 'none',
              }}
            >
              {isActive ? '⚡ ' : '▸ '}
              {b}
            </div>
          );
        })}
      </div>
    </div>
  );
};
