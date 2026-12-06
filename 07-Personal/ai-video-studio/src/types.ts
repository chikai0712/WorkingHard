import type { AccentKey } from './theme';

export interface CaptionCue {
  startSec: number;
  endSec: number;
  text: string;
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
  | 'outro';

export interface SceneConfig {
  id: string;
  type: SceneType;
  chapterId: string;
  durationSec: number;
  audioPath?: string | null;
  popStamp?: string;
  title: string;
  subtitle: string;
  data: Record<string, unknown>;
  captions: CaptionCue[];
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
  captionsPath: string | null;
  chapters: ChapterDef[];
  scenes: SceneConfig[];
}
