import React from 'react';
import { Composition, Still } from 'remotion';
import trailerRaw from '../episodes/channel-trailer/episode.json';
import ep01Raw from '../episodes/ep01-php2shell/episode.json';
import ep02Raw from '../episodes/ep02-meta-muse/episode.json';
import ep02TenMinRaw from '../episodes/ep02-meta-muse-10min/episode.json';
import ep03Raw from '../episodes/ep03-gemini-agent/episode.json';
import ep04Raw from '../episodes/ep04-ai-kids-study-plan-a/episode.json';
import ep05Raw from '../episodes/ep05-chatgpt-privacy/episode.json';
import ep06Raw from '../episodes/ep06-gemini-privacy/episode.json';
import ep07Raw from '../episodes/ep07-claude-privacy/episode.json';
import ep08Raw from '../episodes/ep08-gpt63-astra/episode.json';
import ep09Raw from '../episodes/ep09-ai-eye-recovery/episode.json';
import ep10Raw from '../episodes/ep10-openai-skydive/episode.json';
import ep11Raw from '../episodes/ep11-google-free-ai/episode.json';
import ep12Raw from '../episodes/ep12-meta-muse-video-2/episode.json';
import ep13Raw from '../episodes/ep13-muse-video2-walkthrough/episode.json';
import ep14Raw from '../episodes/ep14-lauren-tan-ai-trust/episode.json';
import ep08StyleTestRaw from '../episodes/ep08-style-test/episode.json';
import frameworkV2Raw from '../episodes/framework-v2-showcase/episode.json';
import { EpisodeVideo } from './EpisodeVideo';
import { ShortsVideo } from './ShortsVideo';
import { ThumbnailCanvas } from './components/ThumbnailCanvas';
import type { EpisodeConfig } from './types';

const ep01 = ep01Raw as EpisodeConfig;
const ep02 = ep02Raw as EpisodeConfig;
const ep02TenMin = ep02TenMinRaw as EpisodeConfig;
const ep03 = ep03Raw as EpisodeConfig;
const ep04 = ep04Raw as EpisodeConfig;
const ep05 = ep05Raw as EpisodeConfig;
const ep06 = ep06Raw as EpisodeConfig;
const ep07 = ep07Raw as EpisodeConfig;
const ep08 = ep08Raw as EpisodeConfig;
const ep09 = ep09Raw as EpisodeConfig;
const ep10 = ep10Raw as EpisodeConfig;
const ep11 = ep11Raw as EpisodeConfig;
const ep12 = ep12Raw as EpisodeConfig;
const ep13 = ep13Raw as EpisodeConfig;
const ep14 = ep14Raw as EpisodeConfig;
const ep08StyleTest = ep08StyleTestRaw as EpisodeConfig;
const frameworkV2 = frameworkV2Raw as EpisodeConfig;
const trailer = trailerRaw as EpisodeConfig;

const sumFramesFor = (ep: EpisodeConfig, sceneIds?: string[]): number => {
  const list = sceneIds
    ? ep.scenes.filter((s) => sceneIds.includes(s.id))
    : ep.scenes;
  return list.reduce((acc, s) => acc + Math.round(s.durationSec * ep.fps), 0);
};

const EP02_SHORT_SCENES = ['S01', 'S06', 'S09'];
const EP01_SHORT_SCENES = ['S03', 'S05', 'S10'];
const EP03_SHORT_SCENES = ['S01', 'S07'];
const EP04_SHORT_SCENES = ['S01', 'S04'];
const EP05_SHORT_SCENES = ['S01', 'S05'];
const EP06_SHORT_SCENES = ['S01', 'S11'];
const EP07_SHORT_SCENES = ['S01', 'S11'];
const EP08_SHORT_SCENES = ['S01', 'S07'];
const EP10_SHORT_SCENES = ['S01', 'S05', 'S08'];
const EP11_SHORT_SCENES = ['S01', 'S02', 'S08'];
const EP12_SHORT_SCENES = ['S01', 'S02', 'S08'];
const EP13_SHORT_SCENES = ['S01', 'S02', 'S08'];
const EP14_SHORT_SCENES = ['S01', 'S03'];
const EP09_SHORT_SCENES = ['S01', 'S03'];

export const RemotionRoot: React.FC = () => {
  return (
    <>
      {/* Complete Episode 14: Lauren Tan (@poteto) — All Code Is Slop (Except Mine) & AI Trust Guardrails */}
      <Composition
        id="EP14-LaurenTan-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep14)}
        fps={ep14.fps}
        width={ep14.width}
        height={ep14.height}
        defaultProps={{
          episode: ep14,
        }}
      />

      {/* Episode 14 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP14-LaurenTan-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep14, EP14_SHORT_SCENES)}
        fps={ep14.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep14,
          shortSceneIds: EP14_SHORT_SCENES,
          hookHeadline: '月交 3000 份程式、出錯不到 0.5%！\nSpaceX 大神怎麼信任 AI？',
          ctaFooter: '倒金字塔心法＋4 大免費開源工具 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 14 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP14-LaurenTan-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep14-lauren-tan-ai-trust/thumbnail-hero.jpg',
          bgObjectPosition: '68% 35%',
          channelTag: 'AI 條條通',
          subtitleTopic: 'SpaceX 大神揭秘',
          topBadge: 'SpaceX 大神揭秘',
          promoStamp: '289萬瘋看!',
          line1: '月交3000份!',
          line2: 'AI零垃圾碼心法!',
          highlightRibbon: '🔥 出錯不到0.5%｜倒金字塔防呆＋4大免費開源工具',
          bottomPill: '🔥 出錯不到0.5%｜倒金字塔防呆＋4大免費開源工具',
        }}
      />

      {/* Complete Episode 13: Meta AI Website Hands-On Test + Muse Video 2 Rollout Prep */}
      <Composition
        id="EP13-MuseVideo2Walkthrough-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep13)}
        fps={ep13.fps}
        width={ep13.width}
        height={ep13.height}
        defaultProps={{
          episode: ep13,
        }}
      />

      {/* Episode 13 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP13-MuseVideo2Walkthrough-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep13, EP13_SHORT_SCENES)}
        fps={ep13.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep13,
          shortSceneIds: EP13_SHORT_SCENES,
          hookHeadline: 'Meta AI 官網實測！\n免登入也要先過這一關？',
          ctaFooter: 'Muse Video 2 上線準備＋隱私費用提醒 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 13 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP13-MuseVideo2Walkthrough-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep13-muse-video2-walkthrough/thumbnail-hero.jpg',
          bgObjectPosition: '62% 40%',
          channelTag: 'AI 條條通',
          subtitleTopic: 'Meta AI 官網實測',
          topBadge: 'Meta AI 官網實測',
          promoStamp: '實測直擊!',
          line1: '0元也卡關!',
          line2: 'Muse Video 2!',
          highlightRibbon: '官網實測・上線準備・隱私與費用提醒',
          bottomPill: '官網實測・上線準備・隱私與費用提醒',
        }}
      />

      {/* Individual EP13 Scene Compositions for rapid visual QA */}
      {ep13.scenes.map((scene) => (
        <Composition
          key={`ep13-${scene.id}`}
          id={`EP13-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep13.fps)}
          fps={ep13.fps}
          width={ep13.width}
          height={ep13.height}
          defaultProps={{
            episode: ep13,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 12: Meta Muse Video 2 (30s Audio Video #1 Benchmark + Cold Water) */}
      <Composition
        id="EP12-MetaMuseVideo2-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep12)}
        fps={ep12.fps}
        width={ep12.width}
        height={ep12.height}
        defaultProps={{
          episode: ep12,
        }}
      />

      {/* Episode 12 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP12-MetaMuseVideo2-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep12, EP12_SHORT_SCENES)}
        fps={ep12.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep12,
          shortSceneIds: EP12_SHORT_SCENES,
          hookHeadline: 'Meta Muse Video 2 教學！\n30 秒有聲 AI 影片怎麼用？',
          ctaFooter: '設定技巧＋隱私與費用提醒 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 12 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP12-MetaMuseVideo2-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep12-meta-muse-video-2/thumbnail-hero.jpg',
          bgObjectPosition: '72% 45%',
          channelTag: 'AI 條條通',
          subtitleTopic: 'Meta Muse Video 2 教學',
          topBadge: 'Meta Muse Video 2 教學',
          promoStamp: '影片榜第1!',
          line1: '30秒有聲片!',
          line2: 'Muse Video 2!',
          highlightRibbon: '30 秒有聲影片・設定技巧・隱私與費用提醒',
          bottomPill: '30 秒有聲影片・設定技巧・隱私與費用提醒',
        }}
      />

      {/* Individual EP12 Scene Compositions for rapid visual QA */}
      {ep12.scenes.map((scene) => (
        <Composition
          key={`ep12-${scene.id}`}
          id={`EP12-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep12.fps)}
          fps={ep12.fps}
          width={ep12.width}
          height={ep12.height}
          defaultProps={{
            episode: ep12,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 11: Google Free AI 1-Year Student Deal (12/31) + 3 Free Tools + Cold Water */}
      <Composition
        id="EP11-GoogleFreeAI-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep11)}
        fps={ep11.fps}
        width={ep11.width}
        height={ep11.height}
        defaultProps={{
          episode: ep11,
        }}
      />

      {/* Episode 11 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP11-GoogleFreeAI-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep11, EP11_SHORT_SCENES)}
        fps={ep11.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep11,
          shortSceneIds: EP11_SHORT_SCENES,
          hookHeadline: '倒數 15 天！Google 免費送 1 年 AI\n非學生也能 0 元拿 3 大神器！',
          ctaFooter: '12/31 領取攻略＋防自動扣款教學 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 11 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP11-GoogleFreeAI-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep11-google-free-ai/thumbnail-hero.jpg',
          bgObjectPosition: '78% 46%',
          channelTag: 'AI 條條通',
          subtitleTopic: '2026/12/31 限時倒數',
          topBadge: '2026/12/31 限時倒數',
          promoStamp: '只剩15天!',
          line1: '免費送1年!',
          line2: 'Google送AI!',
          highlightRibbon: '400GB免費領・非學生3大神器・必看防扣款',
          bottomPill: '400GB免費領・非學生3大神器・必看防扣款',
        }}
      />

      {/* Individual EP11 Scene Compositions for rapid visual QA */}
      {ep11.scenes.map((scene) => (
        <Composition
          key={`ep11-${scene.id}`}
          id={`EP11-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep11.fps)}
          fps={ep11.fps}
          width={ep11.width}
          height={ep11.height}
          defaultProps={{
            episode: ep11,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 09: Screen-Heavy Eye Recovery 3 Habits + 30-Second AI Eye Helper */}
      <Composition
        id="EP09-AIEyeRecovery-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep09)}
        fps={ep09.fps}
        width={ep09.width}
        height={ep09.height}
        defaultProps={{
          episode: ep09,
        }}
      />

      {/* Episode 09 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP09-AIEyeRecovery-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep09, EP09_SHORT_SCENES)}
        fps={ep09.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep09,
          shortSceneIds: EP09_SHORT_SCENES,
          hookHeadline: '盯螢幕 12 小時眼睛快廢了？\n測一下你現在多久沒眨眼！',
          ctaFooter: '實證 3 招回血＋AI 30 秒護眼神器 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 09 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP09-AIEyeRecovery-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep09-ai-eye-recovery/thumbnail-hero.jpg',
          bgObjectPosition: '78% 45%',
          channelTag: 'AI 條條通',
          subtitleTopic: '螢幕族科學回血實戰',
          topBadge: '螢幕族科學回血實戰',
          promoStamp: '螢幕族必存!',
          line1: '3招科學回血',
          line2: 'AI護眼神器!',
          highlightRibbon: '防藍光沒用？・30秒免費做20-20-20護眼小幫手',
          bottomPill: '防藍光沒用？・30秒免費做20-20-20護眼小幫手',
        }}
      />

      {/* Individual EP09 Scene Compositions for rapid visual QA */}
      {ep09.scenes.map((scene) => (
        <Composition
          key={`ep09-${scene.id}`}
          id={`EP09-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep09.fps)}
          fps={ep09.fps}
          width={ep09.width}
          height={ep09.height}
          defaultProps={{
            episode: ep09,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 08: GPT-6.3 Astra Viral Demos + Office 3 Workflows + Privacy Defense */}
      <Composition
        id="EP08-GPT63Astra-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep08)}
        fps={ep08.fps}
        width={ep08.width}
        height={ep08.height}
        defaultProps={{
          episode: ep08,
        }}
      />

      {/* Episode 08 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP08-GPT63Astra-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep08, EP08_SHORT_SCENES)}
        fps={ep08.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep08,
          shortSceneIds: EP08_SHORT_SCENES,
          hookHeadline: 'GPT-6.3 連跑 24 小時？\n看片聽聲＋上班族 3 招！',
          ctaFooter: '3 倍額度＋必鎖防外洩設定 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 08 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP08-GPT63Astra-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep08-gpt63-astra/thumbnail-hero.jpg',
          bgObjectPosition: '78% 46%',
          channelTag: 'AI 條條通',
          subtitleTopic: 'GPT-6.3 Astra 震撼實戰',
          topBadge: 'GPT-6.3 Astra 震撼實戰',
          promoStamp: '2026新旗艦!',
          line1: '連跑24小時',
          line2: 'GPT-6.3太誇張!',
          highlightRibbon: '看片聽聲・3倍額度・上班族3招＋必鎖隱私',
          bottomPill: '看片聽聲・3倍額度・上班族3招＋必鎖隱私',
        }}
      />

      {/* Individual EP08 Scene Compositions for rapid visual QA */}
      {ep08.scenes.map((scene) => (
        <Composition
          key={`ep08-${scene.id}`}
          id={`EP08-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep08.fps)}
          fps={ep08.fps}
          width={ep08.width}
          height={ep08.height}
          defaultProps={{
            episode: ep08,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 10: OpenAI Skydive (Framework v2.0 '先震撼、後冷靜') */}
      <Composition
        id="EP10-OpenAISkydive-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep10)}
        fps={ep10.fps}
        width={ep10.width}
        height={ep10.height}
        defaultProps={{
          episode: ep10,
        }}
      />

      {/* Episode 10 Vertical 9:16 Bilingual YouTube Shorts (<60s, 5-beat condensed formula) */}
      <Composition
        id="EP10-OpenAISkydive-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep10, EP10_SHORT_SCENES)}
        fps={ep10.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep10,
          shortSceneIds: EP10_SHORT_SCENES,
          hookHeadline: '不用滑鼠鍵盤！\nSkydive 講話操控電腦快 26 倍',
          ctaFooter: '真人動容實測＋三盆冷水 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 10 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP10-OpenAISkydive-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep10-openai-skydive/thumbnail-hero.jpg',
          bgObjectPosition: '78% 46%',
          channelTag: 'AI 條條通',
          subtitleTopic: 'OpenAI Skydive 直播實測',
          topBadge: 'OpenAI Skydive 直播實測',
          promoStamp: '快26倍!',
          line1: '不用滑鼠!',
          line2: '講話操控電腦!',
          highlightRibbon: '12/14發表・真人動容實測・先潑三盆冷水',
          bottomPill: '12/14發表・真人動容實測・先潑三盆冷水',
        }}
      />

      {/* Individual EP10 Scene Compositions for rapid visual QA */}
      {ep10.scenes.map((scene) => (
        <Composition
          key={`ep10-${scene.id}`}
          id={`EP10-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep10.fps)}
          fps={ep10.fps}
          width={ep10.width}
          height={ep10.height}
          defaultProps={{
            episode: ep10,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Framework v2.0 ('先震撼、後冷靜') Visual Showcase Composition */}
      <Composition
        id="FrameworkV2-Showcase"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(frameworkV2)}
        fps={frameworkV2.fps}
        width={frameworkV2.width}
        height={frameworkV2.height}
        defaultProps={{
          episode: frameworkV2,
        }}
      />

      {/* EP08 Style Test Demo (~26s: A-class B-Roll + B-class Mascot + C-class Lockscreen & Bumper) */}
      <Composition
        id="EP08-StyleTest-Demo"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep08StyleTest)}
        fps={ep08StyleTest.fps}
        width={ep08StyleTest.width}
        height={ep08StyleTest.height}
        defaultProps={{
          episode: ep08StyleTest,
        }}
      />

      {/* 30-second Channel Introduction Trailer */}
      <Composition
        id="Channel-Trailer-30s"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(trailer)}
        fps={trailer.fps}
        width={trailer.width}
        height={trailer.height}
        defaultProps={{
          episode: trailer,
        }}
      />

      {/* Complete Episode 07: Claude 5 Must-Lock Privacy & Anti-Fraud Settings (2026 Real UI) */}
      <Composition
        id="EP07-ClaudePrivacy-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep07)}
        fps={ep07.fps}
        width={ep07.width}
        height={ep07.height}
        defaultProps={{
          episode: ep07,
        }}
      />

      {/* Episode 07 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP07-ClaudePrivacy-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep07, EP07_SHORT_SCENES)}
        fps={ep07.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep07,
          shortSceneIds: EP07_SHORT_SCENES,
          hookHeadline: '以為 Claude 不訓練？\n個人版沒關竟留 5 年！',
          ctaFooter: '2026 實機 5 開關＋防盜刷鐵律 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 07 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP07-ClaudePrivacy-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep07-claude-privacy/thumbnail-hero.png',
          bgObjectPosition: '78% 46%',
          channelTag: 'AI 條條通',
          subtitleTopic: 'Claude 隱私防雷實戰',
          topBadge: 'Claude 隱私防雷實戰',
          promoStamp: '三部曲壓軸!',
          line1: '必關5開關',
          line2: 'Claude防留5年!',
          highlightRibbon: '關5年訓練・鬼魂無痕・鎖外掛連接器・防刷卡',
          bottomPill: '關5年訓練・鬼魂無痕・鎖外掛連接器・防刷卡',
        }}
      />

      {/* Individual EP07 Scene Compositions for rapid visual QA */}
      {ep07.scenes.map((scene) => (
        <Composition
          key={`ep07-${scene.id}`}
          id={`EP07-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep07.fps)}
          fps={ep07.fps}
          width={ep07.width}
          height={ep07.height}
          defaultProps={{
            episode: ep07,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 06: Google Gemini 6 Must-Lock Privacy & Anti-Fraud Settings (2026 Real UI) */}
      <Composition
        id="EP06-GeminiPrivacy-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep06)}
        fps={ep06.fps}
        width={ep06.width}
        height={ep06.height}
        defaultProps={{
          episode: ep06,
        }}
      />

      {/* Episode 06 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP06-GeminiPrivacy-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep06, EP06_SHORT_SCENES)}
        fps={ep06.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep06,
          shortSceneIds: EP06_SHORT_SCENES,
          hookHeadline: 'Gemini 綁 Gmail 跟付款！\n按讚竟會送人工審查？',
          ctaFooter: '2026 單獨關訓練＋6 大防外洩設定 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 06 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP06-GeminiPrivacy-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep06-gemini-privacy/thumbnail-hero.png',
          bgObjectPosition: '78% 45%',
          channelTag: 'AI 條條通',
          subtitleTopic: 'Gemini 隱私防雷實戰',
          topBadge: 'Gemini 隱私防雷實戰',
          promoStamp: 'Gemini必鎖!',
          line1: '必關6開關',
          line2: 'Gemini防外洩!',
          highlightRibbon: '單獨關訓練・3個月自動刪・鎖Gmail與防刷卡',
          bottomPill: '單獨關訓練・3個月自動刪・鎖Gmail與防刷卡',
        }}
      />

      {/* Individual EP06 Scene Compositions for rapid visual QA */}
      {ep06.scenes.map((scene) => (
        <Composition
          key={`ep06-${scene.id}`}
          id={`EP06-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep06.fps)}
          fps={ep06.fps}
          width={ep06.width}
          height={ep06.height}
          defaultProps={{
            episode: ep06,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 05: ChatGPT 6 Must-Lock Privacy & Anti-Fraud Settings (2026 Real UI) */}
      <Composition
        id="EP05-ChatGPTPrivacy-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep05)}
        fps={ep05.fps}
        width={ep05.width}
        height={ep05.height}
        defaultProps={{
          episode: ep05,
        }}
      />

      {/* Episode 05 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP05-ChatGPTPrivacy-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep05, EP05_SHORT_SCENES)}
        fps={ep05.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep05,
          shortSceneIds: EP05_SHORT_SCENES,
          hookHeadline: '每天用 ChatGPT？\n這 6 個隱私開關沒關超危險！',
          ctaFooter: '完整 6 大設定＋防盜刷 4 紅線 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 05 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP05-ChatGPTPrivacy-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep05-chatgpt-privacy/thumbnail-hero.png',
          bgObjectPosition: '78% 45%',
          channelTag: 'AI 條條通',
          subtitleTopic: 'ChatGPT 隱私防雷實戰',
          topBadge: 'ChatGPT 隱私防雷實戰',
          promoStamp: '必關防外洩!',
          line1: '必鎖6設定',
          line2: 'ChatGPT防外洩!',
          highlightRibbon: '關訓練・清記憶・撤連結・開MFA・防盜刷',
          bottomPill: '關訓練・清記憶・撤連結・開MFA・防盜刷',
        }}
      />

      {/* Individual EP05 Scene Compositions for rapid visual QA */}
      {ep05.scenes.map((scene) => (
        <Composition
          key={`ep05-${scene.id}`}
          id={`EP05-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep05.fps)}
          fps={ep05.fps}
          width={ep05.width}
          height={ep05.height}
          defaultProps={{
            episode: ep05,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 04: AI Study Tutor for Kids (Bilingual ZH/EN audio + subtitles) */}
      <Composition
        id="EP04-AIKidsStudy-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep04)}
        fps={ep04.fps}
        width={ep04.width}
        height={ep04.height}
        defaultProps={{
          episode: ep04,
        }}
      />

      {/* Episode 04 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP04-AIKidsStudy-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep04, EP04_SHORT_SCENES)}
        fps={ep04.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep04,
          shortSceneIds: EP04_SHORT_SCENES,
          hookHeadline: '直接問 AI 寫作業？\n小心考試反掉 17%！',
          ctaFooter: '免費3招把AI變24小時家教 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 04 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP04-AIKidsStudy-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep04-ai-kids-study-plan-a/thumbnail-hero.png',
          bgObjectPosition: '78% 42%',
          channelTag: 'AI 條條通',
          subtitleTopic: '中英雙語字幕・AI 家教實戰',
          topBadge: '中英雙語字幕・AI 家教實戰',
          promoStamp: '中英字幕!',
          line1: '免費3招',
          line2: 'AI變免費家教!',
          highlightRibbon: '中英雙語字幕・直接問答案成績反掉 17%',
          bottomPill: '中英雙語字幕・直接問答案成績反掉 17%',
        }}
      />

      {/* Individual EP04 Scene Compositions for rapid visual QA */}
      {ep04.scenes.map((scene) => (
        <Composition
          key={`ep04-${scene.id}`}
          id={`EP04-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep04.fps)}
          fps={ep04.fps}
          width={ep04.width}
          height={ep04.height}
          defaultProps={{
            episode: ep04,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 03: Google Gemini Agent vs ChatGPT/Meta Muse + Privacy & Hands-On Guide */}
      <Composition
        id="EP03-GeminiAgent-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep03)}
        fps={ep03.fps}
        width={ep03.width}
        height={ep03.height}
        defaultProps={{
          episode: ep03,
        }}
      />

      {/* Episode 03 Vertical 9:16 Bilingual YouTube Shorts (<60s) */}
      <Composition
        id="EP03-GeminiAgent-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep03, EP03_SHORT_SCENES)}
        fps={ep03.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep03,
          shortSceneIds: EP03_SHORT_SCENES,
          hookHeadline: 'Google Gemini 代理開放！\n跟 ChatGPT／Muse 差在哪？',
          ctaFooter: '完整防外洩開關＋3 招實戰指令 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 03 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP03-GeminiAgent-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep03-gemini-agent/thumbnail-hero.jpg',
          bgObjectPosition: '72% 48%',
          channelTag: 'AI 條條通',
          subtitleTopic: 'Gemini 代理 實戰攻略',
          topBadge: 'Gemini 代理 實戰攻略',
          promoStamp: '2026最新!',
          line1: '3強AI對決',
          line2: 'Gemini代理防外洩!',
          highlightRibbon: '🔥 比ChatGPT/Muse強在哪｜3大必鎖隱私＋實戰指令',
          bottomPill: '🔥 比ChatGPT/Muse強在哪｜3大必鎖隱私＋實戰指令',
        }}
      />

      {/* Complete Episode 02 (10-Minute Hands-On Setup Tutorial + Fixed Channel Intro/Outro) */}
      <Composition
        id="EP02-MetaMuse-10Min-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep02TenMin)}
        fps={ep02TenMin.fps}
        width={ep02TenMin.width}
        height={ep02TenMin.height}
        defaultProps={{
          episode: ep02TenMin,
        }}
      />

      {/* Reusable Standalone Fixed Channel Intro (3.5s) */}
      <Composition
        id="Reusable-Channel-Intro"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep02TenMin, ['S02'])}
        fps={ep02TenMin.fps}
        width={1920}
        height={1080}
        defaultProps={{
          episode: ep02TenMin,
          onlySceneIds: ['S02'],
        }}
      />

      {/* Reusable Standalone Fixed Channel Outro (Like + Subscribe + Bell Animation) */}
      <Composition
        id="Reusable-Channel-Outro"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep02TenMin, ['S16'])}
        fps={ep02TenMin.fps}
        width={1920}
        height={1080}
        defaultProps={{
          episode: ep02TenMin,
          onlySceneIds: ['S16'],
        }}
      />

      {/* Individual EP02-10Min Scene Compositions for rapid visual QA */}
      {ep02TenMin.scenes.map((scene) => (
        <Composition
          key={`ep02-10m-${scene.id}`}
          id={`EP02-10M-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep02TenMin.fps)}
          fps={ep02TenMin.fps}
          width={ep02TenMin.width}
          height={ep02TenMin.height}
          defaultProps={{
            episode: ep02TenMin,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 02: Meta Muse Taiwan Launch (3-Min Quick Version) */}
      <Composition
        id="EP02-MetaMuse-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep02)}
        fps={ep02.fps}
        width={ep02.width}
        height={ep02.height}
        defaultProps={{
          episode: ep02,
        }}
      />

      {/* Episode 02 Vertical 9:16 YouTube Shorts Auto-Slice */}
      <Composition
        id="EP02-MetaMuse-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep02, EP02_SHORT_SCENES)}
        fps={ep02.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep02,
          shortSceneIds: EP02_SHORT_SCENES,
          hookHeadline: '關掉手機也能盯降價？\nMeta 免費 AI 必鎖安全設定！',
          ctaFooter: '完整 10 分鐘防外洩教學 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 02 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP02-MetaMuse-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep02-meta-muse/story-privacy-shield.png',
          bgObjectPosition: '76% 48%',
          channelTag: '⚡ AI 條條通',
          subtitleTopic: 'Meta Muse 實戰教學',
          topBadge: 'Meta Muse 實戰教學',
          promoStamp: '免費AI必看!',
          line1: '5招鎖隱私',
          line2: '防外洩・防盜刷!',
          highlightRibbon: '🔥 10 分鐘實機教學｜關訓練・鎖上傳・護錢包',
          bottomPill: '🔥 10 分鐘實機教學｜關訓練・鎖上傳・護錢包',
        }}
      />

      {/* Individual EP02 Scene Compositions for rapid visual QA */}
      {ep02.scenes.map((scene) => (
        <Composition
          key={`ep02-${scene.id}`}
          id={`EP02-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep02.fps)}
          fps={ep02.fps}
          width={ep02.width}
          height={ep02.height}
          defaultProps={{
            episode: ep02,
            onlySceneIds: [scene.id],
          }}
        />
      ))}

      {/* Complete Episode 01 */}
      <Composition
        id="EP01-PHP2Shell-Full"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep01)}
        fps={ep01.fps}
        width={ep01.width}
        height={ep01.height}
        defaultProps={{
          episode: ep01,
        }}
      />

      {/* Episode 01 Vertical 9:16 Bilingual YouTube Shorts */}
      <Composition
        id="EP01-PHP2Shell-Shorts"
        component={ShortsVideo}
        durationInFrames={sumFramesFor(ep01, EP01_SHORT_SCENES)}
        fps={ep01.fps}
        width={1080}
        height={1920}
        defaultProps={{
          episode: ep01,
          shortSceneIds: EP01_SHORT_SCENES,
          hookHeadline: '全球 70% 網站都中招？\n用開餐廳秒懂 PHP2Shell！',
          ctaFooter: '完整 3 行自檢與修補教學 ➜ 點「AI 條條通」看全集',
        }}
      />

      {/* Episode 01 High-CTR Blockbuster Billboard Ad Thumbnail (1280x720) */}
      <Still
        id="EP01-PHP2Shell-Thumbnail"
        component={ThumbnailCanvas}
        width={1280}
        height={720}
        defaultProps={{
          variant: 'ad-poster',
          bgImagePath: 'episodes/ep01-php2shell/clips/clip-01-kitchen-panic.png',
          bgObjectPosition: '74% 44%',
          channelTag: '⚡ AI 條條通',
          subtitleTopic: '資安白話實戰 · EP01',
          topBadge: '資安白話實戰 · EP01',
          promoStamp: 'CVSS 9.2 急!',
          line1: '70%網站危!',
          line2: '3招秒補大洞!',
          highlightRibbon: '🔥 開餐廳秒懂 PHP2Shell｜3 行指令自檢＋重啟',
          bottomPill: '🔥 開餐廳秒懂 PHP2Shell｜3 行指令自檢＋重啟',
        }}
      />

      {/* Quick Highlight Preview */}
      <Composition
        id="EP01-PHP2Shell-Preview"
        component={EpisodeVideo}
        durationInFrames={sumFramesFor(ep01, ['S01', 'S02', 'S03'])}
        fps={ep01.fps}
        width={ep01.width}
        height={ep01.height}
        defaultProps={{
          episode: ep01,
          onlySceneIds: ['S01', 'S02', 'S03'],
        }}
      />

      {/* Individual EP01 Scene Compositions */}
      {ep01.scenes.map((scene) => (
        <Composition
          key={scene.id}
          id={`EP01-${scene.id}-${scene.type}`}
          component={EpisodeVideo}
          durationInFrames={Math.round(scene.durationSec * ep01.fps)}
          fps={ep01.fps}
          width={ep01.width}
          height={ep01.height}
          defaultProps={{
            episode: ep01,
            onlySceneIds: [scene.id],
          }}
        />
      ))}
    </>
  );
};
