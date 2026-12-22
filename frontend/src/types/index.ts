export type Language = 'EN' | 'DE' | 'FR' | 'BG';

export type TabId = 'rules' | 'exams' | 'practice' | 'errors';

export type RuleCategory = 'tenses' | 'grammar' | 'syntax';

export type RuleFilter = 'all' | RuleCategory | 'compare';

export type TopicFilter = 'all' | 'tenses' | 'other';

export type CefrLevel = 'A1' | 'A2' | 'A2+' | 'B1' | 'B1+' | 'B2' | 'B2+' | 'C1';

export type FormulaRole = 'subject' | 'aux' | 'verb' | 'object' | 'operator' | 'text';

export interface FormulaToken {
  text: string;
  role: FormulaRole;
}

export interface CommonMistake {
  wrong: string;
  right: string;
  explanation: string;
}

export interface RuleItem {
  id: string;
  language: Language;
  title: string;
  level: CefrLevel;
  category: RuleCategory;
  formula: FormulaToken[];
  usage: string[];
  signalWords: string[];
  commonMistake: CommonMistake;
}

export interface CompareBlock {
  language: Language;
  title: string;
  level: CefrLevel;
  formula: string;
  example: string;
  note: string;
}

export interface CompareItem {
  id: string;
  topic: string;
  category: RuleCategory;
  summary: string;
  blocks: CompareBlock[];
}

export type SrsStage = 0 | 1 | 2 | 3 | 4;

export interface ErrorLogItem {
  id: string;
  language: Language;
  source: 'exams' | 'writing' | 'speaking';
  category: string;
  prompt?: string;
  userAnswer: string;
  correctAnswer: string;
  explanation: string;
  createdAt: string;
  stage: SrsStage;
  correctStreak: number;
  nextReviewAt: number;
  lastErrorAt: number;
  mastered: boolean;
}

export type VocabLevel = 'A1' | 'A2' | 'B1' | 'B2' | 'C1';

export type VocabLevelFilter = 'all' | 'a1-a2' | 'b1' | 'b2-c1';

export type VocabRating = 'again' | 'good' | 'easy';

export interface VocabCard {
  id: string;
  term: string;
  translation: string;
  example: string;
  level: VocabLevel;
  category: string;
  isCustom?: boolean;
}

export interface VocabSrsRecord {
  id: string;
  language: Language;
  stage: SrsStage;
  correctStreak: number;
  nextReviewAt: number;
  lastReviewedAt: number;
  mastered: boolean;
}

export interface VocabItem {
  id: string;
  language: Language;
  word: string;
  translation: string;
  partOfSpeech: string;
  context?: string;
  level?: CefrLevel;
  savedAt: string;
}

export type ExamMode = 'quick' | 'simulation';

export type QuestionType =
  | 'multiple-choice'
  | 'fill-blank'
  | 'error-correction'
  | 'word-order'
  | 'translation';

export type QuestionSkill = 'all' | 'grammar' | 'vocabulary' | 'translation' | 'word-order';

export interface ExamTrack {
  id: string;
  name: string;
  subtitle: string;
  levels: CefrLevel[];
}

export interface ExamQuestion {
  id: string;
  language: Language;
  trackIds: string[];
  level: CefrLevel;
  category: string;
  ruleId?: string;
  type: QuestionType;
  prompt: string;
  sentence?: string;
  options?: string[];
  tokens?: string[];
  correctAnswer: string;
  acceptedAnswers?: string[];
  hint?: string;
  explanation: string;
}

export interface ExamDataset {
  tracks: ExamTrack[];
  questions: ExamQuestion[];
}

export interface QuizAnswerRecord {
  question: ExamQuestion;
  userAnswer: string;
  isCorrect: boolean;
}

export interface ExamSessionResult {
  id: string;
  language: Language;
  trackName: string;
  level: CefrLevel | 'ALL';
  mode: ExamMode;
  score: number;
  total: number;
  durationSeconds: number;
  completedAt: string;
}

export type PracticeSubTab = 'writing' | 'speaking' | 'reading' | 'vocab';

export interface WritingTask {
  id: string;
  language: Language;
  exam: string;
  title: string;
  level: CefrLevel;
  prompt: string;
  minWords: number;
  durationMinutes: number;
}

export interface SpeakingCard {
  id: string;
  language: Language;
  exam: string;
  level: CefrLevel;
  question: string;
  bullets: string[];
  prepSeconds: number;
}

export interface AiGrammarError {
  wrong: string;
  right: string;
  category: string;
  explanation: string;
}

export interface VocabUpgrade {
  weak: string;
  upgraded: string;
  reason: string;
}

export interface WritingFeedback {
  estimatedLevel: string;
  scoreLabel: string;
  summary: string;
  grammarErrors: AiGrammarError[];
  vocabUpgrades: VocabUpgrade[];
}

export interface SpeakingFeedback {
  estimatedLevel: string;
  summary: string;
  fillerWords: string[];
  grammarErrors: AiGrammarError[];
  naturalVersion: string;
}

export interface ReadingGlossaryEntry {
  translation: string;
  partOfSpeech: string;
}

export interface ReadingQuestion {
  id: string;
  type: 'tfng' | 'multiple-choice';
  prompt: string;
  options: string[];
  correctAnswer: string;
  explanation: string;
}

export interface ReadingPassage {
  id: string;
  language: Language;
  title: string;
  level: CefrLevel;
  sourceTag: string;
  paragraphs: string[];
  translation?: string[];
  glossary: Record<string, ReadingGlossaryEntry>;
  questions: ReadingQuestion[];
}

export interface BackendHealth {
  status: string;
  ollama: boolean;
  model: string;
  whisperAvailable: boolean;
}

export interface UserProfile {
  id: string;
  email: string;
  username: string;
  friend_code: string;
  completed_count: number;
  streak: number;
  errors_count: number;
  active_lang: Language;
  updated_at: string;
}

export type SyncStatus = 'idle' | 'syncing' | 'synced' | 'error';
