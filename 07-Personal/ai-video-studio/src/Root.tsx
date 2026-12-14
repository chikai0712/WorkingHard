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

export const RemotionRoot: React.FC = () => {
  return (
    <>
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
