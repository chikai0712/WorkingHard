import type { AccentKey } from './theme';

export interface CaptionCue {
  startSec: number;
  endSec: number;
  text: string;
  en?: string;
}

export interface ChapterDef {
  id: string;
  label: string;
  startSec: number;
  endSec: number;
}

export interface NewsAlertData {
  severity: string;
  cvss: string;
  date: string;
  cves: Array<{ id: string; label: string }>;
  affectedRange: string;
  impactStat: string;
  impactLabel: string;
}

export interface MappingItem {
  techTerm: string;
  restaurantRole: string;
  note: string;
  accent: AccentKey;
}

export interface MappingBoardData {
  shockHeadline: string;
  shockSubline: string;
  shockSticker: string;
  pivotDurationSec: number;
  items: MappingItem[];
}

export interface KeyMetricsData {
  cards: Array<{
    badge: string;
    accent: AccentKey;
    heading: string;
    metric: string;
    description: string;
  }>;
}

export interface DiagramMetaData {
  cve: string;
  cvss: string;
}

export interface ExploitChainData {
  stages: Array<{
    step: string;
    title: string;
    detail: string;
  }>;
}

export interface TerminalCommandItem {
  cmd: string;
  output: string[];
  highlight: AccentKey;
  callout: string;
}

export interface DemoTerminalData {
  videoPath: string | null;
  recordingHint: string;
  windowTitle: string;
  commands: TerminalCommandItem[];
}

export interface PatchMatrixData {
  patches: Array<{
    branch: string;
    fixed: string;
    status: string;
  }>;
  workarounds: Array<{
    title: string;
    code: string;
  }>;
}

export interface ChecklistData {
  items: Array<{
    tag: string;
    title: string;
    detail: string;
  }>;
}

export interface OutroData {
  actions: string[];
  cta: string;
  nextVideoTitle?: string;
  nextVideoTag?: string;
}

export interface VideoStoryData {
  variant: 'kitchen-panic' | 'waiter-note' | 'shift-change';
  sceneBadge: string;
  mappingChips?: string[];
  clipPath: string | null;
  imagePath?: string | null;
  clipSlotHint: string;
  bubbles: Array<{
    speaker: string;
    accent: AccentKey;
    line: string;
  }>;
  takeaway: string;
}

// === Phase 5: Mass-Market AI Explainer Generic Components ===

export type MascotMood = 'explain' | 'surprise' | 'think' | 'warn' | 'hidden';

export interface BrollHookClip {
  startSec: number;
  endSec: number;
  videoPath?: string | null;
  imagePath?: string | null;
  label?: string;
  motion?: 'push-in' | 'pan-right' | 'pan-left' | 'handheld';
}

export interface BrollHeroOverlay {
  bigStat: string;
  resultLine: string;
  endSec?: number;
}

export interface BrollHookData {
  clips: BrollHookClip[];
  topTag?: string;
  heroOverlay?: BrollHeroOverlay;
}

export interface BenchmarkProofData {
  sourceLabel: string;
  speedHeading: string;
  tiers: Array<{
    label: string;
    valueText: string;
    scorePct: number; // 0-100 bar width
    accent: AccentKey;
  }>;
  taskHeading: string;
  benchmarkName: string;
  humanTime: string;
  humanAnalogy: string;
  aiTime: string;
  speedupBadge: string;
  qualityNote: string;
}

export interface ColdWaterItem {
  order: '01' | '02' | '03';
  category: string; // e.g. '隱私／安全' | '平台／門檻' | '成本／額度'
  headline: string;
  officialClaim: string;
  realityCheck: string;
  accent: AccentKey;
}

export interface ColdWaterData {
  bannerNote: string;
  items: ColdWaterItem[];
}

export interface PreflightCard {
  product: string;
  oldPain: string;
  maxNumber: string;
  demos: {
    extreme: string;
    daily: string;
    pro: string;
  };
  realCase: string;
  threeLimits: {
    privacy: string;
    barrier: string;
    cost: string;
  };
}

export interface CutawayClip {
  /** Scene-local start time in seconds */
  startSec: number;
  /** Scene-local end time in seconds */
  endSec: number;
  /** Real documentary/B-roll MP4 under public/ (preferred) */
  videoPath?: string | null;
  /** Fallback photorealistic still image under public/ */
  imagePath?: string | null;
  /** Optional contextual documentary pill label (e.g. "實景畫面｜深夜連續盯螢幕") */
  label?: string;
  /** Visual presentation mode: full-frame cutaway (default) or floating PiP card */
  layout?: 'fullscreen' | 'pip';
  /** Fallback camera motion when imagePath is used */
  motion?: 'push-in' | 'pan-right' | 'pan-left' | 'handheld';
  /** Optional playback start offset inside source MP4 (seconds) */
  videoStartFromSec?: number;
  /** Optional subtle whoosh SFX on entry (defaults to true) */
  playSfx?: boolean;
}

export interface MicroBumperData {
  tagline: string;
  badge: string;
  headline?: string;
  accent?: AccentKey;
}

export interface BeforeAfterSplitData {
  beforeLabel: string;
  beforeHeadline: string;
  beforeBullets: string[];
  beforeMetric: string;
  afterLabel: string;
  afterHeadline: string;
  afterBullets: string[];
  afterMetric: string;
  bottomVerdict: string;
  imagePath?: string | null;
}

export interface AnalogyStageData {
  badge: string;
  badgeSuffix?: string;
  imagePath?: string | null;
  analogyTitle: string;
  analogyDesc: string;
  floatingPills?: Array<{
    icon: string;
    text: string;
    startRatio: number;
    top: string;
    left?: string;
    right?: string;
    accent: string;
  }>;
  hudBadge?: {
    title: string;
    subtitle: string;
  } | null;
  mappingRows: Array<{
    aiConcept: string;
    everydayRole: string;
    accent: AccentKey;
  }>;
  bottomTakeaway: string;
}

export interface PhoneChatMessage {
  sender: 'user' | 'ai' | 'status';
  text: string;
  timestamp?: string;
}

export interface LockscreenNotification {
  app: string;
  time: string;
  title: string;
  body: string;
  icon?: string;
  appearSec?: number;
}

export interface PhoneChatMockupData {
  variant?: 'chat' | 'lockscreen';
  lockTime?: string;
  lockDate?: string;
  notifications?: LockscreenNotification[];
  appName: string;
  appStatus: string;
  messages: PhoneChatMessage[];
  sideTitle: string;
  sideSteps: Array<{
    step: string;
    label: string;
    detail: string;
    accent: AccentKey;
  }>;
}

export interface ImpactMeterData {
  meters: Array<{
    label: string;
    score: number; // 0-100
    scoreText: string;
    detail: string;
    accent: AccentKey;
  }>;
  verdictBadge: string;
  verdictText: string;
}

export interface MythVsFactData {
  pairs: Array<{
    myth: string;
    fact: string;
    badge: string;
    accent: AccentKey;
  }>;
}

export interface KenBurnsEvidenceData {
  sourceName: string;
  sourceUrl: string;
  dateTag: string;
  imagePath?: string | null;
  headline: string;
  highlights: Array<{
    tag: string;
    text: string;
    accent: AccentKey;
  }>;
  focusBox?: {
    topPct: number;
    leftPct: number;
    widthPct: number;
    heightPct: number;
    label: string;
  };
}

// === Phase 8: Reusable Fixed Channel Intro / Outro + Step-by-Step Tutorial ===

export interface ChannelIntroData {
  badge: string;
  tagline: string;
  pillars?: string[];
  accent?: AccentKey;
}

export interface ChannelOutroData {
  headline: string;
  discussionPrompt?: string;
  leftCardTitle: string;
  leftCardSub: string;
  rightCardTitle: string;
  rightCardSub: string;
}

export interface TutorialFocusStep {
  startSec: number;
  topPct: number;
  leftPct: number;
  widthPct: number;
  heightPct: number;
  label: string;
  imagePath?: string;
  accent?: AccentKey;
  /** Optional simulated click + toggle-OFF badge overlay (e.g. turning off AI training switch) */
  clickToggleOffSec?: number;
  toggleOffBadge?: string;
  /** Optional 4-card warning overlay appearing at end of scene */
  warningOverlaySec?: number;
  warningOverlayTitle?: string;
  warningOverlayItems?: string[];
}

export interface TutorialStepData {
  screenHeader: string;
  menuPath: string;
  imagePath?: string | null;
  videoPath?: string | null;
  calloutBanner?: string;
  motionStory?: 'download-compare';
  focusBox?: {
    topPct: number;
    leftPct: number;
    widthPct: number;
    heightPct: number;
    label: string;
  };
  focusSteps?: TutorialFocusStep[];
  uiRows?: Array<{
    label: string;
    sub: string;
    toggleText: string;
    beforeToggleText?: string;
    highlighted?: boolean;
    accent: AccentKey;
  }>;
  steps: Array<{
    num: string;
    title: string;
    detail: string;
    accent: AccentKey;
  }>;
  promptBox?: string;
  soulPreview?: {
    startSec: number;
    endSec: number;
    title: string;
    subtitle: string;
    chips: Array<{
      label: string;
      appearSec: number;
      accent: AccentKey;
    }>;
  };
  animatedFolders?: {
    clickButtonSec: number;
    heading: string;
    folders: Array<{
      icon: string;
      name: string;
      desc: string;
      badge: string;
      appearSec: number;
      accent: AccentKey;
    }>;
    selectFolderIndex?: number;
    selectSec?: number;
    doneBanner?: string;
  };
}

export type SceneType =
  | 'news-alert'
  | 'mapping-board'
  | 'key-metrics'
  | 'video-story'
  | 'oom-diagram'
  | 'uaf-diagram'
  | 'exploit-chain'
  | 'demo-terminal'
  | 'patch-matrix'
  | 'checklist'
  | 'outro'
  | 'micro-bumper'
  | 'cover-billboard'
  | 'channel-intro'
  | 'channel-outro'
  | 'tutorial-step'
  | 'before-after'
  | 'analogy-stage'
  | 'phone-chat'
  | 'impact-meter'
  | 'myth-vs-fact'
  | 'evidence-layer'
  | 'broll-hook'
  | 'benchmark-proof'
  | 'cold-water';

export interface SceneConfig {
  id: string;
  type: SceneType;
  chapterId: string;
  durationSec: number;
  audioPath?: string | null;
  sfxPath?: string | null;
  hideChrome?: boolean;
  mascotMood?: MascotMood;
  popStamp?: string;
  title: string;
  subtitle: string;
  data: Record<string, unknown>;
  /** Optional mid-scene documentary/B-roll cutaways to break slide fatigue */
  cutaways?: CutawayClip[];
  captions: CaptionCue[];
}

export interface MascotConfig {
  enabled: boolean;
  assets: Partial<Record<Exclude<MascotMood, 'hidden'>, string>>;
}

export interface EpisodeConfig {
  id: string;
  channelName: string;
  episodeTag: string;
  title: string;
  fps: number;
  width: number;
  height: number;
  audioPath: string | null;
  bgmPath?: string | null;
  transitionSfxPath?: string | null;
  captionsPath: string | null;
  framework?: 'shock-then-calm' | 'classic';
  preflight?: PreflightCard;
  mascot?: MascotConfig;
  chapters: ChapterDef[];
  scenes: SceneConfig[];
}
