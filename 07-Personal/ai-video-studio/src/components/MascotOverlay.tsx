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
import { theme } from '../theme';
import type { MascotConfig, MascotMood } from '../types';

interface MascotOverlayProps {
  config: MascotConfig;
  mood: MascotMood;
  isSpeaking: boolean;
  sceneLocalFrame: number;
}

export const MascotOverlay: React.FC<MascotOverlayProps> = ({
  config,
  mood,
  isSpeaking,
  sceneLocalFrame,
}) => {
  const globalFrame = useCurrentFrame();
  const { fps } = useVideoConfig();

  if (!config.enabled || mood === 'hidden') return null;

  const assetPath = config.assets[mood] ?? config.assets.explain;
  if (!assetPath) return null;

  const isVideo = /\.(mp4|webm|mov)$/i.test(assetPath);

  const popIn = spring({
    frame: sceneLocalFrame,
    fps,
    config: { damping: 14, stiffness: 190 },
  });

  // Gentle organic breathing + subtle lively talk bounce when voiceover speaks
  const breathe = Math.sin(globalFrame / 16) * 0.018;
  const talkBobY = isSpeaking ? Math.sin(globalFrame / 4.2) * 3.5 : Math.sin(globalFrame / 22) * 1.5;
  const tiltDeg = isSpeaking ? Math.sin(globalFrame / 11) * 2.2 : Math.sin(globalFrame / 28) * 1.1;
  const ringPulse = isSpeaking ? 0.55 + 0.45 * Math.sin(globalFrame / 3.8) : 0;

  return (
    <div
      style={{
        position: 'absolute',
        right: 28,
        bottom: 148, // Safely above bilingual SubtitleBar & YouTube bottom-right controls
        zIndex: 25,
        pointerEvents: 'none',
        transform: `translateY(${talkBobY + interpolate(popIn, [0, 1], [18, 0])}px) scale(${interpolate(popIn, [0, 1], [0.85, 1])})`,
        opacity: Math.min(1, popIn * 1.4),
      }}
    >
      {/* Subtle outer speaking pulse ring */}
      {isSpeaking && (
        <div
          style={{
            position: 'absolute',
            inset: -9,
            borderRadius: 999,
            border: `4px solid rgba(250, 204, 21, ${0.35 + ringPulse * 0.55})`,
            transform: `scale(${1 + ringPulse * 0.045})`,
          }}
        />
      )}

      {/* Circular Comic PiP Frame (Zero green-screen spill!) */}
      <div
        style={{
          width: 158,
          height: 158,
          borderRadius: 999,
          overflow: 'hidden',
          border: `5px solid ${theme.colors.ink}`,
          boxShadow: isSpeaking
            ? '0 0 0 4px #FACC15, 7px 7px 0px #0F172A'
            : '0 0 0 3px #FFFFFF, 6px 6px 0px #0F172A',
          backgroundColor: '#E0F2FE',
          position: 'relative',
        }}
      >
        {isVideo ? (
          <Loop durationInFrames={Math.round(5 * fps)}>
            <OffthreadVideo
              src={staticFile(assetPath)}
              muted
              style={{
                width: '100%',
                height: '100%',
                objectFit: 'cover',
                transform: `scale(${1.04 + breathe})`,
              }}
            />
          </Loop>
        ) : (
          <Img
            src={staticFile(assetPath)}
            style={{
              width: '100%',
              height: '100%',
              objectFit: 'cover',
              transform: `scale(${1.05 + breathe}) rotate(${tiltDeg}deg)`,
            }}
          />
        )}
      </div>
    </div>
  );
};
