import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';
import type {
  ErrorLogItem,
  ExamSessionResult,
  Language,
  RuleFilter,
  SrsStage,
  TabId,
  VocabItem,
  VocabRating,
  VocabSrsRecord,
} from '../types';

const STORAGE_PREFIX = 'lingua_archive_v2_';
const LANG_STORAGE_KEY = `${STORAGE_PREFIX}lang`;
const ERRORS_STORAGE_KEY = `${STORAGE_PREFIX}errors`;
const EXAM_HISTORY_STORAGE_KEY = `${STORAGE_PREFIX}exam_history`;
const VOCAB_STORAGE_KEY = `${STORAGE_PREFIX}vocab`;
const SEEN_QUESTIONS_STORAGE_KEY = `${STORAGE_PREFIX}seen_questions`;
const ACTIVITY_DATES_STORAGE_KEY = `${STORAGE_PREFIX}activity_dates`;

const LEGACY_STORAGE_KEYS = [
  'lingua_archive_lang',
  'lingua_archive_errors',
  'lingua_archive_exam_history',
  'lingua_archive_vocab',
  'lingua_archive_seen_questions',
];

const PROGRESS_STORAGE_KEYS = [
  ERRORS_STORAGE_KEY,
  EXAM_HISTORY_STORAGE_KEY,
  VOCAB_STORAGE_KEY,
  SEEN_QUESTIONS_STORAGE_KEY,
  ACTIVITY_DATES_STORAGE_KEY,
];

function getLocalDateKey(date: Date = new Date()): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

function computeStreak(dates: string[]): number {
  if (dates.length === 0) return 0;
  const dateSet = new Set(dates);
  const cursor = new Date();
  const todayKey = getLocalDateKey(cursor);
  if (!dateSet.has(todayKey)) {
    cursor.setDate(cursor.getDate() - 1);
    if (!dateSet.has(getLocalDateKey(cursor))) {
      return 0;
    }
  }
  let count = 0;
  while (dateSet.has(getLocalDateKey(cursor))) {
    count += 1;
    cursor.setDate(cursor.getDate() - 1);
  }
  return count;
}

const HOUR_MS = 3_600_000;
const DAY_MS = 86_400_000;
export const SRS_STAGE_DELAYS_MS: readonly number[] = [
  HOUR_MS,
  DAY_MS,
  3 * DAY_MS,
  7 * DAY_MS,
];

export const DAILY_NEW_VOCAB_LIMIT = 20;

interface VocabDailyState {
  date: string;
  counts: Record<Language, number>;
}

function emptyDailyCounts(): Record<Language, number> {
  return { EN: 0, DE: 0, FR: 0, BG: 0 };
}

function createEmptyVocabDailyState(): VocabDailyState {
  return { date: getLocalDateKey(), counts: emptyDailyCounts() };
}

function getErrorsStorageKey(scope: string): string {
  return `${STORAGE_PREFIX}errors_${scope}`;
}

function getVocabStorageKey(scope: string): string {
  return `${STORAGE_PREFIX}vocab_${scope}`;
}

function getVocabSrsStorageKey(scope: string): string {
  return `${STORAGE_PREFIX}vocab_srs_${scope}`;
}

function getVocabDailyStorageKey(scope: string): string {
  return `${STORAGE_PREFIX}vocab_daily_${scope}`;
}

function getMasteredQuestionsStorageKey(scope: string): string {
  return `${STORAGE_PREFIX}mastered_questions_${scope}`;
}

function readMasteredQuestionsForScope(scope: string): string[] {
  return readJsonArray<string>(getMasteredQuestionsStorageKey(scope));
}

export function getVocabEasyIntervalLabel(stage: SrsStage): string {
  switch (stage) {
    case 0:
      return '1 дн.';
    case 1:
      return '3 дн.';
    case 2:
      return '7 дн.';
    case 3:
    case 4:
      return 'Освоено';
  }
}

function purgeLegacyStorage(): void {
  try {
    for (const key of LEGACY_STORAGE_KEYS) {
      window.localStorage.removeItem(key);
    }
  } catch {
    // Ignore storage access errors in restricted environments
  }
}

export function isErrorDue(item: ErrorLogItem, nowMs: number = Date.now()): boolean {
  return !item.mastered && item.nextReviewAt <= nowMs;
}

export function getNextSrsIntervalLabel(stage: SrsStage): string {
  switch (stage) {
    case 0:
      return '1 ч';
    case 1:
      return '1 дн.';
    case 2:
      return '3 дн.';
    case 3:
      return '7 дн.';
    case 4:
      return 'Освоено';
  }
}

export function formatTimeUntilReview(nextReviewAt: number, nowMs: number = Date.now()): string {
  const diffMs = nextReviewAt - nowMs;
  if (diffMs <= 0) return 'сейчас';
  if (diffMs < HOUR_MS) {
    const minutes = Math.max(1, Math.ceil(diffMs / 60_000));
    return `через ${minutes} мин`;
  }
  if (diffMs < DAY_MS) {
    const hours = Math.ceil(diffMs / HOUR_MS);
    return `через ${hours} ч`;
  }
  const days = Math.ceil(diffMs / DAY_MS);
  return `через ${days} дн.`;
}

function normalizeErrorItem(raw: unknown): ErrorLogItem | null {
  if (!raw || typeof raw !== 'object') return null;
  const obj = raw as Record<string, unknown>;
  if (
    typeof obj.id !== 'string' ||
    (obj.language !== 'EN' && obj.language !== 'DE' && obj.language !== 'FR' && obj.language !== 'BG') ||
    typeof obj.userAnswer !== 'string' ||
    typeof obj.correctAnswer !== 'string' ||
    typeof obj.category !== 'string'
  ) {
    return null;
  }

  const createdAt =
    typeof obj.createdAt === 'string' && obj.createdAt ? obj.createdAt : new Date().toISOString();
  const createdMs = Date.parse(createdAt);
  const fallbackErrorAt = Number.isFinite(createdMs) ? createdMs : Date.now();

  const rawStage = obj.stage;
  const hasValidStage =
    typeof rawStage === 'number' && Number.isInteger(rawStage) && rawStage >= 0 && rawStage <= 4;

  const stage: SrsStage = hasValidStage ? (rawStage as SrsStage) : 0;
  const correctStreak =
    hasValidStage &&
    typeof obj.correctStreak === 'number' &&
    Number.isInteger(obj.correctStreak) &&
    obj.correctStreak >= 0
      ? obj.correctStreak
      : 0;
  const nextReviewAt =
    hasValidStage && typeof obj.nextReviewAt === 'number' && Number.isFinite(obj.nextReviewAt)
      ? obj.nextReviewAt
      : 0;
  const lastErrorAt =
    typeof obj.lastErrorAt === 'number' && Number.isFinite(obj.lastErrorAt)
      ? obj.lastErrorAt
      : fallbackErrorAt;

  const source =
    obj.source === 'exams' || obj.source === 'writing' || obj.source === 'speaking'
      ? obj.source
      : 'exams';

  return {
    id: obj.id,
    language: obj.language,
    source,
    category: obj.category,
    prompt: typeof obj.prompt === 'string' ? obj.prompt : undefined,
    userAnswer: obj.userAnswer,
    correctAnswer: obj.correctAnswer,
    explanation: typeof obj.explanation === 'string' ? obj.explanation : '',
    createdAt,
    stage,
    correctStreak,
    nextReviewAt,
    lastErrorAt,
    mastered: Boolean(obj.mastered),
  };
}

function readErrorsForScope(scope: string): ErrorLogItem[] {
  try {
    const scopedKey = getErrorsStorageKey(scope);
    let raw = window.localStorage.getItem(scopedKey);
    if (raw === null && scope === 'guest') {
      raw = window.localStorage.getItem(ERRORS_STORAGE_KEY);
    }
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    if (!Array.isArray(parsed)) return [];
    const normalized: ErrorLogItem[] = [];
    for (const entry of parsed) {
      const item = normalizeErrorItem(entry);
      if (item) normalized.push(item);
    }
    return normalized;
  } catch {
    return [];
  }
}

function readVocabForScope(scope: string): VocabItem[] {
  try {
    const scopedKey = getVocabStorageKey(scope);
    let raw = window.localStorage.getItem(scopedKey);
    if (raw === null && scope === 'guest') {
      raw = window.localStorage.getItem(VOCAB_STORAGE_KEY);
    }
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    return Array.isArray(parsed) ? (parsed as VocabItem[]) : [];
  } catch {
    return [];
  }
}

function readVocabSrsForScope(scope: string): Record<string, VocabSrsRecord> {
  try {
    const raw = window.localStorage.getItem(getVocabSrsStorageKey(scope));
    if (!raw) return {};
    const parsed: unknown = JSON.parse(raw);
    if (!parsed || typeof parsed !== 'object' || Array.isArray(parsed)) return {};
    return parsed as Record<string, VocabSrsRecord>;
  } catch {
    return {};
  }
}

function readVocabDailyForScope(scope: string): VocabDailyState {
  const today = getLocalDateKey();
  try {
    const raw = window.localStorage.getItem(getVocabDailyStorageKey(scope));
    if (!raw) return createEmptyVocabDailyState();
    const parsed: unknown = JSON.parse(raw);
    if (!parsed || typeof parsed !== 'object') return createEmptyVocabDailyState();
    const obj = parsed as Partial<VocabDailyState>;
    if (obj.date !== today || !obj.counts || typeof obj.counts !== 'object') {
      return createEmptyVocabDailyState();
    }
    return {
      date: today,
      counts: {
        EN: Number.isFinite(obj.counts.EN) ? Number(obj.counts.EN) : 0,
        DE: Number.isFinite(obj.counts.DE) ? Number(obj.counts.DE) : 0,
        FR: Number.isFinite(obj.counts.FR) ? Number(obj.counts.FR) : 0,
        BG: Number.isFinite(obj.counts.BG) ? Number(obj.counts.BG) : 0,
      },
    };
  } catch {
    return createEmptyVocabDailyState();
  }
}

function readInitialLanguage(): Language {
  purgeLegacyStorage();
  try {
    const saved = window.localStorage.getItem(LANG_STORAGE_KEY);
    if (saved === 'EN' || saved === 'DE' || saved === 'FR' || saved === 'BG') {
      return saved;
    }
  } catch {
    // Ignore storage access errors in restricted environments
  }
  return 'EN';
}

function readJsonArray<T>(key: string): T[] {
  try {
    const raw = window.localStorage.getItem(key);
    if (!raw) return [];
    const parsed: unknown = JSON.parse(raw);
    return Array.isArray(parsed) ? (parsed as T[]) : [];
  } catch {
    return [];
  }
}

function writeJson(key: string, value: unknown): void {
  try {
    window.localStorage.setItem(key, JSON.stringify(value));
  } catch {
    // Ignore storage access errors
  }
}

export interface AddErrorInput {
  language: Language;
  source: 'exams' | 'writing' | 'speaking';
  category: string;
  prompt?: string;
  userAnswer: string;
  correctAnswer: string;
  explanation: string;
}

interface AppContextValue {
  language: Language;
  setLanguage: (language: Language) => void;
  activeTab: TabId;
  setActiveTab: (tab: TabId) => void;
  ruleFilter: RuleFilter;
  setRuleFilter: (filter: RuleFilter) => void;
  searchQuery: string;
  setSearchQuery: (query: string) => void;
  isSearchOpen: boolean;
  toggleSearch: () => void;
  closeSearch: () => void;
  isOnline: boolean;
  errors: ErrorLogItem[];
  dueErrorsCount: number;
  nowMs: number;
  setAccountScope: (accountId: string | null) => void;
  addError: (input: AddErrorInput) => void;
  reviewError: (id: string, remembered: boolean) => void;
  toggleMastered: (id: string) => void;
  removeError: (id: string) => void;
  examHistory: ExamSessionResult[];
  recordExamResult: (result: ExamSessionResult) => void;
  vocabulary: VocabItem[];
  addVocabItem: (input: Omit<VocabItem, 'id' | 'savedAt'>) => void;
  removeVocabItem: (id: string) => void;
  vocabSrs: Record<string, VocabSrsRecord>;
  vocabDailyNewCount: number;
  rateVocabCard: (cardId: string, cardLanguage: Language, rating: VocabRating) => void;
  seenQuestionIds: string[];
  markQuestionsSeen: (ids: string[]) => void;
  resetSeenQuestions: (language: Language) => void;
  masteredQuestionIds: string[];
  markQuestionsMastered: (ids: string[]) => void;
  streak: number;
  resetAllProgress: () => void;
}

const AppContext = createContext<AppContextValue | null>(null);

export function AppProvider({ children }: { children: ReactNode }) {
  const [language, setLanguageState] = useState<Language>(readInitialLanguage);
  const [activeTab, setActiveTab] = useState<TabId>('rules');
  const [ruleFilter, setRuleFilter] = useState<RuleFilter>('all');
  const [searchQuery, setSearchQuery] = useState('');
  const [isSearchOpen, setIsSearchOpen] = useState(false);
  const [isOnline, setIsOnline] = useState(() =>
    typeof navigator !== 'undefined' ? navigator.onLine : true
  );
  const [accountScope, setAccountScopeState] = useState<string>('guest');
  const [nowMs, setNowMs] = useState<number>(() => Date.now());
  const [errors, setErrors] = useState<ErrorLogItem[]>(() => readErrorsForScope('guest'));
  const [examHistory, setExamHistory] = useState<ExamSessionResult[]>(() =>
    readJsonArray<ExamSessionResult>(EXAM_HISTORY_STORAGE_KEY)
  );
  const [vocabulary, setVocabulary] = useState<VocabItem[]>(() => readVocabForScope('guest'));
  const [vocabSrs, setVocabSrs] = useState<Record<string, VocabSrsRecord>>(() =>
    readVocabSrsForScope('guest')
  );
  const [vocabDailyState, setVocabDailyState] = useState<VocabDailyState>(() =>
    readVocabDailyForScope('guest')
  );
  const [seenQuestionIds, setSeenQuestionIds] = useState<string[]>(() =>
    readJsonArray<string>(SEEN_QUESTIONS_STORAGE_KEY)
  );
  const [masteredQuestionIds, setMasteredQuestionIds] = useState<string[]>(() =>
    readMasteredQuestionsForScope('guest')
  );
  const [activityDates, setActivityDates] = useState<string[]>(() =>
    readJsonArray<string>(ACTIVITY_DATES_STORAGE_KEY)
  );

  const setAccountScope = useCallback((accountId: string | null) => {
    const nextScope = accountId ?? 'guest';
    setAccountScopeState((prev) => {
      if (prev === nextScope) return prev;
      setErrors(readErrorsForScope(nextScope));
      setVocabulary(readVocabForScope(nextScope));
      setVocabSrs(readVocabSrsForScope(nextScope));
      setVocabDailyState(readVocabDailyForScope(nextScope));
      setMasteredQuestionIds(readMasteredQuestionsForScope(nextScope));
      return nextScope;
    });
  }, []);

  const recordTodayActivity = useCallback(() => {
    const todayKey = getLocalDateKey();
    setActivityDates((prev) => {
      if (prev.includes(todayKey)) return prev;
      const next = [...prev, todayKey].slice(-365);
      writeJson(ACTIVITY_DATES_STORAGE_KEY, next);
      return next;
    });
  }, []);

  const setLanguage = useCallback((next: Language) => {
    setLanguageState(next);
    try {
      window.localStorage.setItem(LANG_STORAGE_KEY, next);
    } catch {
      // Ignore storage access errors
    }
  }, []);

  const toggleSearch = useCallback(() => {
    setIsSearchOpen((prev) => {
      if (prev) {
        setSearchQuery('');
      }
      return !prev;
    });
  }, []);

  const closeSearch = useCallback(() => {
    setIsSearchOpen(false);
    setSearchQuery('');
  }, []);

  const addError = useCallback(
    (input: AddErrorInput) => {
      const currentMs = Date.now();
      const nowIso = new Date(currentMs).toISOString();
      const storageKey = getErrorsStorageKey(accountScope);
      setErrors((prev) => {
        const existingIndex = prev.findIndex(
          (item) =>
            item.language === input.language &&
            item.correctAnswer.trim().toLowerCase() === input.correctAnswer.trim().toLowerCase() &&
            (item.prompt ?? '') === (input.prompt ?? '')
        );

        let next: ErrorLogItem[];
        if (existingIndex >= 0) {
          const existing = prev[existingIndex];
          const updated: ErrorLogItem = {
            ...existing,
            userAnswer: input.userAnswer,
            explanation: input.explanation,
            source: input.source,
            category: input.category,
            stage: 0,
            correctStreak: 0,
            nextReviewAt: currentMs,
            lastErrorAt: currentMs,
            mastered: false,
          };
          next = [updated, ...prev.filter((_, i) => i !== existingIndex)];
        } else {
          const created: ErrorLogItem = {
            id: `err-${currentMs}-${Math.random().toString(36).slice(2, 8)}`,
            language: input.language,
            source: input.source,
            category: input.category,
            prompt: input.prompt,
            userAnswer: input.userAnswer,
            correctAnswer: input.correctAnswer,
            explanation: input.explanation,
            createdAt: nowIso,
            stage: 0,
            correctStreak: 0,
            nextReviewAt: currentMs,
            lastErrorAt: currentMs,
            mastered: false,
          };
          next = [created, ...prev];
        }

        writeJson(storageKey, next);
        return next;
      });
      setNowMs(currentMs);
      recordTodayActivity();
    },
    [accountScope, vocabSrs, recordTodayActivity]
  );

  const reviewError = useCallback(
    (id: string, remembered: boolean) => {
      const currentMs = Date.now();
      const storageKey = getErrorsStorageKey(accountScope);
      setErrors((prev) => {
        const next = prev.map((item) => {
          if (item.id !== id) return item;
          if (!remembered) {
            return {
              ...item,
              stage: 0 as SrsStage,
              correctStreak: 0,
              nextReviewAt: currentMs,
              lastErrorAt: currentMs,
              mastered: false,
            };
          }
          if (item.stage >= 4) {
            return {
              ...item,
              stage: 4 as SrsStage,
              correctStreak: item.correctStreak + 1,
              mastered: true,
            };
          }
          const delay = SRS_STAGE_DELAYS_MS[item.stage];
          const nextStage = (item.stage + 1) as SrsStage;
          return {
            ...item,
            stage: nextStage,
            correctStreak: item.correctStreak + 1,
            nextReviewAt: currentMs + delay,
            mastered: false,
          };
        });
        writeJson(storageKey, next);
        return next;
      });
      setNowMs(currentMs);
      recordTodayActivity();
    },
    [accountScope, vocabSrs, recordTodayActivity]
  );

  const toggleMastered = useCallback(
    (id: string) => {
      const currentMs = Date.now();
      const storageKey = getErrorsStorageKey(accountScope);
      setErrors((prev) => {
        const next = prev.map((item) => {
          if (item.id !== id) return item;
          if (item.mastered) {
            return {
              ...item,
              mastered: false,
              stage: 0 as SrsStage,
              correctStreak: 0,
              nextReviewAt: currentMs,
            };
          }
          return {
            ...item,
            mastered: true,
            stage: 4 as SrsStage,
          };
        });
        writeJson(storageKey, next);
        return next;
      });
      setNowMs(currentMs);
      recordTodayActivity();
    },
    [accountScope, vocabSrs, recordTodayActivity]
  );

  const removeError = useCallback(
    (id: string) => {
      const storageKey = getErrorsStorageKey(accountScope);
      setErrors((prev) => {
        const next = prev.filter((item) => item.id !== id);
        writeJson(storageKey, next);
        return next;
      });
    },
    [accountScope]
  );

  const recordExamResult = useCallback((result: ExamSessionResult) => {
    setExamHistory((prev) => {
      const next = [result, ...prev].slice(0, 20);
      writeJson(EXAM_HISTORY_STORAGE_KEY, next);
      return next;
    });
    recordTodayActivity();
  }, [recordTodayActivity]);

  const addVocabItem = useCallback(
    (input: Omit<VocabItem, 'id' | 'savedAt'>) => {
      const normalizedWord = input.word.trim().toLowerCase();
      if (!normalizedWord) return;
      const storageKey = getVocabStorageKey(accountScope);
      setVocabulary((prev) => {
        const exists = prev.some(
          (item) => item.language === input.language && item.word.toLowerCase() === normalizedWord
        );
        if (exists) return prev;
        const created: VocabItem = {
          id: `voc-${Date.now()}-${Math.random().toString(36).slice(2, 7)}`,
          language: input.language,
          word: input.word.trim(),
          translation: input.translation,
          partOfSpeech: input.partOfSpeech,
          context: input.context,
          level: input.level,
          savedAt: new Date().toISOString(),
        };
        const next = [created, ...prev];
        writeJson(storageKey, next);
        return next;
      });
      recordTodayActivity();
    },
    [accountScope, recordTodayActivity]
  );

  const removeVocabItem = useCallback(
    (id: string) => {
      const storageKey = getVocabStorageKey(accountScope);
      const srsKey = getVocabSrsStorageKey(accountScope);
      setVocabulary((prev) => {
        const next = prev.filter((item) => item.id !== id);
        writeJson(storageKey, next);
        return next;
      });
      setVocabSrs((prev) => {
        if (!(id in prev)) return prev;
        const next = { ...prev };
        delete next[id];
        writeJson(srsKey, next);
        return next;
      });
    },
    [accountScope]
  );

  const rateVocabCard = useCallback(
    (cardId: string, cardLanguage: Language, rating: VocabRating) => {
      const currentMs = Date.now();
      const srsKey = getVocabSrsStorageKey(accountScope);
      const dailyKey = getVocabDailyStorageKey(accountScope);
      const isNewCard = !vocabSrs[cardId];

      setVocabSrs((prev) => {
        const existing = prev[cardId];
        const currentStage: SrsStage = existing ? existing.stage : 0;
        const currentStreak = existing ? existing.correctStreak : 0;

        let updated: VocabSrsRecord;
        if (rating === 'again') {
          updated = {
            id: cardId,
            language: cardLanguage,
            stage: 0,
            correctStreak: 0,
            nextReviewAt: currentMs,
            lastReviewedAt: currentMs,
            mastered: false,
          };
        } else if (rating === 'good') {
          if (currentStage >= 4) {
            updated = {
              id: cardId,
              language: cardLanguage,
              stage: 4,
              correctStreak: currentStreak + 1,
              nextReviewAt: currentMs,
              lastReviewedAt: currentMs,
              mastered: true,
            };
          } else {
            const nextStage = (currentStage + 1) as SrsStage;
            updated = {
              id: cardId,
              language: cardLanguage,
              stage: nextStage,
              correctStreak: currentStreak + 1,
              nextReviewAt: currentMs + SRS_STAGE_DELAYS_MS[currentStage],
              lastReviewedAt: currentMs,
              mastered: false,
            };
          }
        } else {
          if (currentStage >= 3) {
            updated = {
              id: cardId,
              language: cardLanguage,
              stage: 4,
              correctStreak: currentStreak + 1,
              nextReviewAt: currentMs,
              lastReviewedAt: currentMs,
              mastered: true,
            };
          } else {
            const nextStage = (currentStage + 2) as SrsStage;
            updated = {
              id: cardId,
              language: cardLanguage,
              stage: nextStage,
              correctStreak: currentStreak + 1,
              nextReviewAt: currentMs + SRS_STAGE_DELAYS_MS[currentStage + 1],
              lastReviewedAt: currentMs,
              mastered: false,
            };
          }
        }

        const next = { ...prev, [cardId]: updated };
        writeJson(srsKey, next);
        return next;
      });

      if (isNewCard) {
        const today = getLocalDateKey();
        setVocabDailyState((prev) => {
          const base = prev.date === today ? prev : { date: today, counts: emptyDailyCounts() };
          const next: VocabDailyState = {
            date: today,
            counts: {
              ...base.counts,
              [cardLanguage]: (base.counts[cardLanguage] ?? 0) + 1,
            },
          };
          writeJson(dailyKey, next);
          return next;
        });
      }

      setNowMs(currentMs);
      recordTodayActivity();
    },
    [accountScope, vocabSrs, recordTodayActivity]
  );

  const markQuestionsSeen = useCallback((ids: string[]) => {
    if (ids.length === 0) return;
    setSeenQuestionIds((prev) => {
      const existing = new Set(prev);
      let changed = false;
      for (const id of ids) {
        if (!existing.has(id)) {
          existing.add(id);
          changed = true;
        }
      }
      if (!changed) return prev;
      const next = Array.from(existing);
      writeJson(SEEN_QUESTIONS_STORAGE_KEY, next);
      return next;
    });
    recordTodayActivity();
  }, [recordTodayActivity]);

  const resetSeenQuestions = useCallback((lang: Language) => {
    const prefix = `${lang.toLowerCase()}-`;
    setSeenQuestionIds((prev) => {
      const next = prev.filter((id) => !id.startsWith(prefix));
      if (next.length === prev.length) return prev;
      writeJson(SEEN_QUESTIONS_STORAGE_KEY, next);
      return next;
    });
  }, []);

  const markQuestionsMastered = useCallback(
    (ids: string[]) => {
      if (ids.length === 0) return;
      const storageKey = getMasteredQuestionsStorageKey(accountScope);
      setMasteredQuestionIds((prev) => {
        const existing = new Set(prev);
        let changed = false;
        for (const id of ids) {
          if (!existing.has(id)) {
            existing.add(id);
            changed = true;
          }
        }
        if (!changed) return prev;
        const next = Array.from(existing);
        writeJson(storageKey, next);
        return next;
      });
      recordTodayActivity();
    },
    [accountScope, recordTodayActivity]
  );

  const resetAllProgress = useCallback(() => {
    setErrors([]);
    setExamHistory([]);
    setVocabulary([]);
    setVocabSrs({});
    setVocabDailyState(createEmptyVocabDailyState());
    setSeenQuestionIds([]);
    setMasteredQuestionIds([]);
    setActivityDates([]);
    try {
      for (const key of PROGRESS_STORAGE_KEYS) {
        window.localStorage.removeItem(key);
      }
      window.localStorage.removeItem(getErrorsStorageKey(accountScope));
      window.localStorage.removeItem(getVocabStorageKey(accountScope));
      window.localStorage.removeItem(getVocabSrsStorageKey(accountScope));
      window.localStorage.removeItem(getVocabDailyStorageKey(accountScope));
      window.localStorage.removeItem(getMasteredQuestionsStorageKey(accountScope));
      for (const key of LEGACY_STORAGE_KEYS) {
        window.localStorage.removeItem(key);
      }
    } catch {
      // Ignore storage access errors
    }
  }, [accountScope]);

  useEffect(() => {
    const handleOnline = () => setIsOnline(true);
    const handleOffline = () => setIsOnline(false);

    window.addEventListener('online', handleOnline);
    window.addEventListener('offline', handleOffline);
    return () => {
      window.removeEventListener('online', handleOnline);
      window.removeEventListener('offline', handleOffline);
    };
  }, []);

  useEffect(() => {
    const refreshClock = () => setNowMs(Date.now());
    const intervalId = window.setInterval(refreshClock, 60_000);
    window.addEventListener('focus', refreshClock);
    return () => {
      window.clearInterval(intervalId);
      window.removeEventListener('focus', refreshClock);
    };
  }, []);

  const dueErrorsCount = useMemo(
    () => errors.filter((item) => item.language === language && isErrorDue(item, nowMs)).length,
    [errors, language, nowMs]
  );

  const vocabDailyNewCount = useMemo(() => {
    const today = getLocalDateKey();
    if (vocabDailyState.date !== today) return 0;
    return vocabDailyState.counts[language] ?? 0;
  }, [vocabDailyState, language]);

  const streak = useMemo(() => computeStreak(activityDates), [activityDates]);

  const value = useMemo<AppContextValue>(
    () => ({
      language,
      setLanguage,
      activeTab,
      setActiveTab,
      ruleFilter,
      setRuleFilter,
      searchQuery,
      setSearchQuery,
      isSearchOpen,
      toggleSearch,
      closeSearch,
      isOnline,
      errors,
      dueErrorsCount,
      nowMs,
      setAccountScope,
      addError,
      reviewError,
      toggleMastered,
      removeError,
      examHistory,
      recordExamResult,
      vocabulary,
      addVocabItem,
      removeVocabItem,
      vocabSrs,
      vocabDailyNewCount,
      rateVocabCard,
      seenQuestionIds,
      markQuestionsSeen,
      resetSeenQuestions,
      masteredQuestionIds,
      markQuestionsMastered,
      streak,
      resetAllProgress,
    }),
    [
      language,
      setLanguage,
      activeTab,
      ruleFilter,
      searchQuery,
      isSearchOpen,
      toggleSearch,
      closeSearch,
      isOnline,
      errors,
      dueErrorsCount,
      nowMs,
      setAccountScope,
      addError,
      reviewError,
      toggleMastered,
      removeError,
      examHistory,
      recordExamResult,
      vocabulary,
      addVocabItem,
      removeVocabItem,
      vocabSrs,
      vocabDailyNewCount,
      rateVocabCard,
      seenQuestionIds,
      markQuestionsSeen,
      resetSeenQuestions,
      masteredQuestionIds,
      markQuestionsMastered,
      streak,
      resetAllProgress,
    ]
  );

  return <AppContext.Provider value={value}>{children}</AppContext.Provider>;
}

export function useAppStore(): AppContextValue {
  const ctx = useContext(AppContext);
  if (!ctx) {
    throw new Error('useAppStore must be used within AppProvider');
  }
  return ctx;
}
