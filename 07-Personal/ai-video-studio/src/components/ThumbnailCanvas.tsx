import React from 'react';
import { AbsoluteFill, Img, staticFile } from 'remotion';
import { theme } from '../theme';

export type ThumbnailProps = {
  bgImagePath: string;
  topBadge: string;
  line1: string;
  line2: string;
  bottomPill: string;
  /**
   * 'ad-poster'  : High-impact YouTube blockbuster billboard-ad poster (DEFAULT — mega 155px+ headline + vibrant sunburst + comic sticker)
   * 'title-card' : Editorial giant-typography title card
   * 'split'      : Legacy left-text / right-image split
   */
  variant?: 'ad-poster' | 'title-card' | 'split';
  channelTag?: string;
  subtitleTopic?: string;
  highlightRibbon?: string;
  featureTags?: string[];
  bgObjectPosition?: string;
  promoStamp?: string;
  /** Optional kinetic animation values (used when rendered inside CoverBillboardScene at 00:00) */
  heroScale?: number;
  stampScale?: number;
  shimmerX?: number;
};

const SunburstRays: React.FC = () => {
  const rays = Array.from({ length: 18 }, (_, i) => i * 20);
  return (
    <svg
      viewBox="0 0 1280 720"
      style={{
        position: 'absolute',
        inset: 0,
        width: '100%',
        height: '100%',
        pointerEvents: 'none',
      }}
    >
      <defs>
        <radialGradient id="adSpot" cx="76%" cy="52%" r="65%">
          <stop offset="0%" stopColor="#FFE600" stopOpacity="0.45" />
          <stop offset="38%" stopColor="#38BDF8" stopOpacity="0.22" />
          <stop offset="100%" stopColor="#091332" stopOpacity="0" />
        </radialGradient>
      </defs>
      <rect width="1280" height="720" fill="url(#adSpot)" />
      <g transform="translate(960, 380)" opacity="0.16">
        {rays.map((deg) => (
          <polygon
            key={deg}
            points="0,0 -110,-1200 110,-1200"
            fill="#FFE600"
            transform={`rotate(${deg})`}
          />
        ))}
      </g>
    </svg>
  );
};

export const ThumbnailCanvas: React.FC<ThumbnailProps> = ({
  bgImagePath,
  topBadge,
  line1,
  line2,
  bottomPill,
  variant = 'ad-poster',
  channelTag,
  subtitleTopic,
  highlightRibbon,
  featureTags,
  bgObjectPosition = '76% 48%',
  promoStamp,
  heroScale = 1,
  stampScale = 1,
  shimmerX = -400,
}) => {
  if (variant === 'ad-poster') {
    const brandText = channelTag || '⚡ AI 條條通';
    const topicText = subtitleTopic || topBadge;
    const footerSlogan = highlightRibbon || bottomPill;
    const leadStatMatch = line1.match(/^(\d+%?)([\s\S]*)$/);

    return (
      <AbsoluteFill
        style={{
          background:
            'linear-gradient(125deg, #091436 0%, #102A6B 46%, #1D4ED8 100%)',
          fontFamily: theme.fonts.sans,
          overflow: 'hidden',
        }}
      >
        {/* Vibrant comic sunburst rays & hero spotlight */}
        <SunburstRays />

        {/* Bright, vivid hero illustration anchored on right half (minimal dark wash so hero pops!) */}
        <Img
          src={staticFile(bgImagePath)}
          style={{
            position: 'absolute',
            right: -35,
            top: -10,
            width: '66%',
            height: '104%',
            objectFit: 'cover',
            objectPosition: bgObjectPosition,
            transform: `scale(${heroScale})`,
            filter: 'contrast(1.08) saturate(1.18)',
            WebkitMaskImage:
              'linear-gradient(90deg, transparent 0%, rgba(0,0,0,0.22) 22%, rgba(0,0,0,0.92) 48%, #000 100%)',
            maskImage:
              'linear-gradient(90deg, transparent 0%, rgba(0,0,0,0.22) 22%, rgba(0,0,0,0.92) 48%, #000 100%)',
          }}
        />

        {/* Crisp readable left-side contrast gradient (leaves right hero vivid!) */}
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background:
              'linear-gradient(92deg, rgba(8,16,44,0.92) 0%, rgba(12,26,68,0.82) 46%, rgba(12,26,68,0.25) 66%, rgba(12,26,68,0) 84%)',
          }}
        />

        {/* Bold Billboard Poster Outer Rim Border */}
        <div
          style={{
            position: 'absolute',
            inset: 10,
            borderRadius: 22,
            border: '5px solid rgba(255, 230, 0, 0.78)',
            boxShadow: 'inset 0 0 36px rgba(56, 189, 248, 0.25)',
            pointerEvents: 'none',
          }}
        />

        {/* Top-Right Slanted Comic Promo Stamp */}
        {promoStamp && (
          <div
            style={{
              position: 'absolute',
              top: 28,
              right: 30,
              transform: `rotate(7deg) scale(${stampScale})`,
              backgroundColor: '#FF2E54',
              color: '#FFE600',
              fontSize: 40,
              fontWeight: 900,
              padding: '12px 26px',
              borderRadius: 20,
              border: '5px solid #FFE600',
              boxShadow: '7px 7px 0px #090D16',
              letterSpacing: 1.5,
              whiteSpace: 'nowrap',
              zIndex: 8,
            }}
          >
            {promoStamp}
          </div>
        )}

        {/* Main Blockbuster Ad Poster Typography Stack */}
        <div
          style={{
            position: 'absolute',
            top: 32,
            left: 44,
            right: 44,
            bottom: 30,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
            zIndex: 5,
          }}
        >
          {/* Row 1: Big Bold Channel Masthead Billboard with Official ∞⚡ Logo */}
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: 16,
            }}
          >
            <div
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: 12,
                backgroundColor: '#09122B',
                color: '#FFE600',
                fontSize: 40,
                fontWeight: 900,
                padding: '6px 24px 6px 14px',
                borderRadius: 16,
                border: '4px solid #FFE600',
                boxShadow: '6px 6px 0px #090D16',
                letterSpacing: 2,
                whiteSpace: 'nowrap',
              }}
            >
              <Img
                src={staticFile('branding/logo-transparent-1024x1024.png')}
                style={{
                  width: 58,
                  height: 58,
                  objectFit: 'contain',
                  filter: 'drop-shadow(0 0 8px rgba(56, 189, 248, 0.7))',
                }}
              />
              <span>{brandText.replace(/^⚡\s*/, '')}</span>
            </div>
            <div
              style={{
                backgroundColor: 'rgba(9, 13, 22, 0.85)',
                color: '#FFFFFF',
                fontSize: 34,
                fontWeight: 900,
                padding: '12px 24px',
                borderRadius: 14,
                border: '3px solid #38BDF8',
                boxShadow: '5px 5px 0px rgba(0,0,0,0.65)',
                letterSpacing: 1,
                whiteSpace: 'nowrap',
              }}
            >
              {topicText}
            </div>
          </div>

          {/* Row 2: GIGANTIC Tilted 2-Line Billboard Ad Headline */}
          <div
            style={{
              display: 'flex',
              flexDirection: 'column',
              alignItems: 'flex-start',
              gap: 14,
              transform: 'rotate(-2deg)',
              transformOrigin: 'left center',
              marginTop: -6,
            }}
          >
            {/* Mega Line 1 */}
            <div
              style={{
                fontSize: 152,
                fontWeight: 900,
                color: '#FFE600',
                lineHeight: 0.96,
                letterSpacing: 2,
                paintOrder: 'stroke fill',
                WebkitTextStroke: '18px #090D16',
                textShadow: '10px 14px 0px #090D16',
                whiteSpace: 'nowrap',
                position: 'relative',
              }}
            >
              {leadStatMatch ? (
                <>
                  <span
                    style={{
                      color: '#38BDF8',
                      fontSize: 178,
                      marginRight: 6,
                      paintOrder: 'stroke fill',
                      WebkitTextStroke: '20px #090D16',
                    }}
                  >
                    {leadStatMatch[1]}
                  </span>
                  {leadStatMatch[2].trim()}
                </>
              ) : (
                line1
              )}
            </div>

            {/* Mega Line 2 on Slanted High-Impact Red Ad Banner */}
            <div
              style={{
                position: 'relative',
                overflow: 'hidden',
                background: 'linear-gradient(95deg, #E11D48 0%, #FF2E54 55%, #DC2626 100%)',
                color: '#FFFFFF',
                fontSize: 108,
                fontWeight: 900,
                lineHeight: 1.05,
                padding: '14px 36px 18px',
                borderRadius: 22,
                border: '6px solid #FFE600',
                boxShadow: '11px 13px 0px #090D16',
                letterSpacing: 3,
                paintOrder: 'stroke fill',
                WebkitTextStroke: '10px #090D16',
                textShadow: '5px 7px 0px rgba(0, 0, 0, 0.88)',
                whiteSpace: 'nowrap',
              }}
            >
              {line2}
              {/* Animated light sweep during CoverBillboardScene */}
              {shimmerX > -350 && (
                <div
                  style={{
                    position: 'absolute',
                    top: -40,
                    bottom: -40,
                    left: shimmerX,
                    width: 140,
                    background:
                      'linear-gradient(90deg, transparent 0%, rgba(255,255,255,0.45) 50%, transparent 100%)',
                    transform: 'skewX(-22deg)',
                    pointerEvents: 'none',
                  }}
                />
              )}
            </div>
          </div>

          {/* Row 3: Bold Single-Line Bottom Ad Slogan (hugs text cleanly, safely left of YouTube duration badge) */}
          <div
            style={{
              alignSelf: 'flex-start',
              width: 'fit-content',
              backgroundColor: 'rgba(9, 13, 22, 0.92)',
              color: '#FFFFFF',
              fontSize: 36,
              fontWeight: 900,
              padding: '12px 28px',
              borderRadius: 16,
              border: '4px solid #38BDF8',
              boxShadow: '7px 7px 0px #090D16',
              letterSpacing: 1,
              whiteSpace: 'nowrap',
            }}
          >
            {footerSlogan}
          </div>
        </div>
      </AbsoluteFill>
    );
  }

  if (variant === 'title-card') {
    const brandText = channelTag || 'AI 條條通';
    const topicText = subtitleTopic || topBadge;
    const ribbonText = highlightRibbon || bottomPill;
    const chips = featureTags && featureTags.length > 0 ? featureTags : [];
    const numMatch = line1.match(/^(\d+)([\s\S]*)$/);

    return (
      <AbsoluteFill
        style={{
          backgroundColor: '#070D1C',
          fontFamily: theme.fonts.sans,
          overflow: 'hidden',
        }}
      >
        <Img
          src={staticFile(bgImagePath)}
          style={{
            position: 'absolute',
            right: -40,
            top: 0,
            width: '68%',
            height: '100%',
            objectFit: 'cover',
            objectPosition: bgObjectPosition,
            opacity: 0.94,
            WebkitMaskImage:
              'linear-gradient(90deg, transparent 0%, rgba(0,0,0,0.35) 28%, rgba(0,0,0,0.95) 62%, #000 100%)',
            maskImage:
              'linear-gradient(90deg, transparent 0%, rgba(0,0,0,0.35) 28%, rgba(0,0,0,0.95) 62%, #000 100%)',
          }}
        />
        <div
          style={{
            position: 'absolute',
            inset: 0,
            background:
              'linear-gradient(92deg, #070D1C 0%, rgba(7,13,28,0.97) 52%, rgba(7,13,28,0.82) 68%, rgba(7,13,28,0.28) 86%, rgba(7,13,28,0.12) 100%)',
          }}
        />
        <div
          style={{
            position: 'absolute',
            top: 36,
            left: 52,
            right: 48,
            bottom: 34,
            display: 'flex',
            flexDirection: 'column',
            justifyContent: 'space-between',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: 18 }}>
            <div
              style={{
                background: 'linear-gradient(135deg, #0EA5E9 0%, #2563EB 100%)',
                color: '#FFFFFF',
                fontSize: 38,
                fontWeight: 900,
                padding: '10px 26px',
                borderRadius: 14,
                border: '3px solid #BAE6FD',
              }}
            >
              {brandText}
            </div>
            <div
              style={{
                backgroundColor: 'rgba(15, 23, 42, 0.86)',
                color: '#E2E8F0',
                fontSize: 36,
                fontWeight: 800,
                padding: '10px 24px',
                borderRadius: 14,
                border: '2px solid rgba(148, 163, 184, 0.45)',
              }}
            >
              {topicText}
            </div>
          </div>

          <div style={{ display: 'flex', flexDirection: 'column', gap: 6, maxWidth: 980 }}>
            <div
              style={{
                fontSize: 122,
                fontWeight: 900,
                color: '#FFFFFF',
                lineHeight: 1.06,
                paintOrder: 'stroke fill',
                WebkitTextStroke: '14px #070D1C',
                textShadow: '8px 10px 0px rgba(0, 0, 0, 0.95)',
              }}
            >
              {numMatch ? (
                <>
                  <span style={{ color: '#38BDF8', fontSize: 142, marginRight: 8 }}>
                    {numMatch[1]}
                  </span>
                  {numMatch[2].trim()}
                </>
              ) : (
                line1
              )}
            </div>
            <div
              style={{
                fontSize: 128,
                fontWeight: 900,
                color: '#FACC15',
                lineHeight: 1.05,
                paintOrder: 'stroke fill',
                WebkitTextStroke: '14px #070D1C',
                textShadow: '8px 11px 0px rgba(0, 0, 0, 0.95)',
              }}
            >
              {line2}
            </div>
          </div>

          <div
            style={{
              alignSelf: 'flex-start',
              backgroundColor: '#E11D48',
              color: '#FFFFFF',
              fontSize: 52,
              fontWeight: 900,
              padding: '14px 32px',
              borderRadius: 18,
              border: '4px solid #FFFFFF',
              boxShadow: '8px 8px 0px #000000',
            }}
          >
            {ribbonText}
          </div>

          {chips.length > 0 && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 16, maxWidth: 960 }}>
              {chips.map((tag, i) => (
                <div
                  key={i}
                  style={{
                    backgroundColor: 'rgba(15, 23, 42, 0.92)',
                    color: '#F8FAFC',
                    fontSize: 34,
                    fontWeight: 900,
                    padding: '12px 24px',
                    borderRadius: 14,
                    border: '3px solid #FACC15',
                  }}
                >
                  {tag}
                </div>
              ))}
            </div>
          )}
        </div>
      </AbsoluteFill>
    );
  }

  return (
    <AbsoluteFill
      style={{
        backgroundColor: '#0F172A',
        fontFamily: theme.fonts.sans,
        overflow: 'hidden',
      }}
    >
      <Img
        src={staticFile(bgImagePath)}
        style={{ width: '100%', height: '100%', objectFit: 'cover' }}
      />
      <div
        style={{
          position: 'absolute',
          inset: 0,
          background:
            'linear-gradient(95deg, rgba(15,23,42,0.96) 0%, rgba(15,23,42,0.84) 44%, rgba(15,23,42,0.12) 64%, rgba(15,23,42,0) 100%)',
        }}
      />
      <div
        style={{
          position: 'absolute',
          top: 52,
          left: 48,
          bottom: 52,
          width: 575,
          display: 'flex',
          flexDirection: 'column',
          justifyContent: 'center',
          gap: 22,
        }}
      >
        <div
          style={{
            alignSelf: 'flex-start',
            backgroundColor: theme.colors.danger,
            color: '#FFFFFF',
            fontSize: 32,
            fontWeight: 900,
            padding: '10px 26px',
            borderRadius: 16,
            border: '4px solid #FFFFFF',
            boxShadow: '6px 6px 0px #000000',
          }}
        >
          {topBadge}
        </div>
        <div
          style={{
            fontSize: 88,
            fontWeight: 900,
            color: theme.colors.popYellow,
            lineHeight: 1.08,
            paintOrder: 'stroke fill',
            WebkitTextStroke: '10px #0F172A',
            textShadow: '6px 8px 0px rgba(0, 0, 0, 0.92)',
          }}
        >
          {line1}
        </div>
        <div
          style={{
            fontSize: 64,
            fontWeight: 900,
            color: '#FFFFFF',
            lineHeight: 1.15,
            paintOrder: 'stroke fill',
            WebkitTextStroke: '8px #0F172A',
            textShadow: '5px 7px 0px rgba(0, 0, 0, 0.92)',
          }}
        >
          {line2}
        </div>
        <div
          style={{
            alignSelf: 'flex-start',
            marginTop: 6,
            backgroundColor: theme.colors.popYellow,
            color: theme.colors.ink,
            fontSize: 28,
            fontWeight: 900,
            padding: '10px 24px',
            borderRadius: 999,
            border: '4px solid #0F172A',
            boxShadow: '6px 6px 0px #000000',
          }}
        >
          {bottomPill}
        </div>
      </div>
    </AbsoluteFill>
  );
};
