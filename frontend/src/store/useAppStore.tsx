import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from 'react';
import type { ErrorLogItem, ExamSessionResult, Language, RuleFilter, TabId, VocabItem } from '../types';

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

const DAY_MS = 86_400_000;
const SRS_STEPS = [1, 3, 7, 14];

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
  return !item.mastered && new Date(item.nextReviewAt).getTime() <= nowMs;
}

export function getNextSrsStep(currentDays: number): number | 'mastered' {
  if (currentDays >= 14) return 'mastered';
  const next = SRS_STEPS.find((step) => step > currentDays);
  return next ?? 'mastered';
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
  addError: (input: AddErrorInput) => void;
  reviewError: (id: string, remembered: boolean) => void;
  toggleMastered: (id: string) => void;
  removeError: (id: string) => void;
  examHistory: ExamSessionResult[];
  recordExamResult: (result: ExamSessionResult) => void;
  vocabulary: VocabItem[];
  addVocabItem: (input: Omit<VocabItem, 'id' | 'savedAt'>) => void;
  removeVocabItem: (id: string) => void;
  seenQuestionIds: string[];
  markQuestionsSeen: (ids: string[]) => void;
  resetSeenQuestions: (language: Language) => void;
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
  const [errors, setErrors] = useState<ErrorLogItem[]>(() =>
    readJsonArray<ErrorLogItem>(ERRORS_STORAGE_KEY)
  );
  const [examHistory, setExamHistory] = useState<ExamSessionResult[]>(() =>
    readJsonArray<ExamSessionResult>(EXAM_HISTORY_STORAGE_KEY)
  );
  const [vocabulary, setVocabulary] = useState<VocabItem[]>(() =>
    readJsonArray<VocabItem>(VOCAB_STORAGE_KEY)
  );
  const [seenQuestionIds, setSeenQuestionIds] = useState<string[]>(() =>
    readJsonArray<string>(SEEN_QUESTIONS_STORAGE_KEY)
  );
  const [activityDates, setActivityDates] = useState<string[]>(() =>
    readJsonArray<string>(ACTIVITY_DATES_STORAGE_KEY)
  );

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

  const addError = useCallback((input: AddErrorInput) => {
    const nowIso = new Date().toISOString();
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
          nextReviewAt: nowIso,
          intervalDays: 0,
          mastered: false,
        };
        next = [updated, ...prev.filter((_, i) => i !== existingIndex)];
      } else {
        const created: ErrorLogItem = {
          id: `err-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`,
          language: input.language,
          source: input.source,
          category: input.category,
          prompt: input.prompt,
          userAnswer: input.userAnswer,
          correctAnswer: input.correctAnswer,
          explanation: input.explanation,
          createdAt: nowIso,
          nextReviewAt: nowIso,
          intervalDays: 0,
          mastered: false,
        };
        next = [created, ...prev];
      }

      writeJson(ERRORS_STORAGE_KEY, next);
      return next;
    });
    recordTodayActivity();
  }, [recordTodayActivity]);

  const reviewError = useCallback((id: string, remembered: boolean) => {
    const nowMs = Date.now();
    setErrors((prev) => {
      const next = prev.map((item) => {
        if (item.id !== id) return item;
        if (!remembered) {
          return {
            ...item,
            intervalDays: 1,
            mastered: false,
            nextReviewAt: new Date(nowMs + DAY_MS).toISOString(),
          };
        }
        const nextStep = getNextSrsStep(item.intervalDays);
        if (nextStep === 'mastered') {
          return {
            ...item,
            intervalDays: 14,
            mastered: true,
            nextReviewAt: new Date(nowMs + 14 * DAY_MS).toISOString(),
          };
        }
        return {
          ...item,
          intervalDays: nextStep,
          mastered: false,
          nextReviewAt: new Date(nowMs + nextStep * DAY_MS).toISOString(),
        };
      });
      writeJson(ERRORS_STORAGE_KEY, next);
      return next;
    });
    recordTodayActivity();
  }, [recordTodayActivity]);

  const toggleMastered = useCallback((id: string) => {
    const nowIso = new Date().toISOString();
    setErrors((prev) => {
      const next = prev.map((item) => {
        if (item.id !== id) return item;
        if (item.mastered) {
          return {
            ...item,
            mastered: false,
            intervalDays: 0,
            nextReviewAt: nowIso,
          };
        }
        return {
          ...item,
          mastered: true,
        };
      });
      writeJson(ERRORS_STORAGE_KEY, next);
      return next;
    });
    recordTodayActivity();
  }, [recordTodayActivity]);

  const removeError = useCallback((id: string) => {
    setErrors((prev) => {
      const next = prev.filter((item) => item.id !== id);
      writeJson(ERRORS_STORAGE_KEY, next);
      return next;
    });
  }, []);

  const recordExamResult = useCallback((result: ExamSessionResult) => {
    setExamHistory((prev) => {
      const next = [result, ...prev].slice(0, 20);
      writeJson(EXAM_HISTORY_STORAGE_KEY, next);
      return next;
    });
    recordTodayActivity();
  }, [recordTodayActivity]);

  const addVocabItem = useCallback((input: Omit<VocabItem, 'id' | 'savedAt'>) => {
    const normalizedWord = input.word.trim().toLowerCase();
    if (!normalizedWord) return;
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
        savedAt: new Date().toISOString(),
      };
      const next = [created, ...prev];
      writeJson(VOCAB_STORAGE_KEY, next);
      return next;
    });
    recordTodayActivity();
  }, [recordTodayActivity]);

  const removeVocabItem = useCallback((id: string) => {
    setVocabulary((prev) => {
      const next = prev.filter((item) => item.id !== id);
      writeJson(VOCAB_STORAGE_KEY, next);
      return next;
    });
  }, []);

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

  const resetAllProgress = useCallback(() => {
    setErrors([]);
    setExamHistory([]);
    setVocabulary([]);
    setSeenQuestionIds([]);
    setActivityDates([]);
    try {
      for (const key of PROGRESS_STORAGE_KEYS) {
        window.localStorage.removeItem(key);
      }
      for (const key of LEGACY_STORAGE_KEYS) {
        window.localStorage.removeItem(key);
      }
    } catch {
      // Ignore storage access errors
    }
  }, []);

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

  const dueErrorsCount = useMemo(() => {
    const nowMs = Date.now();
    return errors.filter((item) => item.language === language && isErrorDue(item, nowMs)).length;
  }, [errors, language]);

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
      addError,
      reviewError,
      toggleMastered,
      removeError,
      examHistory,
      recordExamResult,
      vocabulary,
      addVocabItem,
      removeVocabItem,
      seenQuestionIds,
      markQuestionsSeen,
      resetSeenQuestions,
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
      addError,
      reviewError,
      toggleMastered,
      removeError,
      examHistory,
      recordExamResult,
      vocabulary,
      addVocabItem,
      removeVocabItem,
      seenQuestionIds,
      markQuestionsSeen,
      resetSeenQuestions,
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
