import React from 'react';
import {
  AbsoluteFill,
  Audio,
  interpolate,
  staticFile,
  useCurrentFrame,
  useVideoConfig,
} from 'remotion';
import { ThumbnailCanvas, type ThumbnailProps } from './ThumbnailCanvas';

export type CoverBillboardData = Omit<ThumbnailProps, 'heroScale' | 'stampScale' | 'shimmerX'>;

/**
 * Full-bleed 1920x1080 animated "Big Cover Billboard Opener" (2.5s at 00:00).
 * Frame 0 is 100% crisp and visible so Google Drive & YouTube previews immediately show
 * the blockbuster ad-poster cover, followed by a subtle zoom punch, pulsing comic stamp,
 * and glossy light sweep before cutting into the channel intro.
 */
export const CoverBillboardScene: React.FC<{ data: CoverBillboardData }> = ({ data }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();

  // Gentle kinetic zoom punch (starts already crisp at frame 0!)
  const heroScale = interpolate(frame, [0, durationInFrames], [1.0, 1.07], {
    extrapolateRight: 'clamp',
  });
  const stampScale = 1 + 0.055 * Math.sin((frame / 9) * Math.PI);
  const shimmerX = interpolate(frame, [6, Math.min(48, durationInFrames - 6)], [-240, 1180], {
    extrapolateLeft: 'clamp',
    extrapolateRight: 'clamp',
  });

  // Smooth quick exit scale-out in final 6 frames
  const exitOpacity = interpolate(
    frame,
    [Math.max(0, durationInFrames - 6), durationInFrames],
    [1, 0.85],
    { extrapolateLeft: 'clamp', extrapolateRight: 'clamp' }
  );

  return (
    <AbsoluteFill style={{ backgroundColor: '#091436', opacity: exitOpacity }}>
      <Audio src={staticFile('sfx/whoosh.mp3')} volume={0.28} />
      <div
        style={{
          width: 1280,
          height: 720,
          transform: 'scale(1.5)',
          transformOrigin: 'top left',
          position: 'relative',
        }}
      >
        <ThumbnailCanvas
          {...data}
          variant="ad-poster"
          heroScale={heroScale}
          stampScale={stampScale}
          shimmerX={shimmerX}
        />
      </div>
    </AbsoluteFill>
  );
};
