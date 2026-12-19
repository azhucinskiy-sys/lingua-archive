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

const LANG_STORAGE_KEY = 'lingua_archive_lang';
const ERRORS_STORAGE_KEY = 'lingua_archive_errors';
const EXAM_HISTORY_STORAGE_KEY = 'lingua_archive_exam_history';
const VOCAB_STORAGE_KEY = 'lingua_archive_vocab';
const DAY_MS = 86_400_000;
const SRS_STEPS = [1, 3, 7, 14];

export function isErrorDue(item: ErrorLogItem, nowMs: number = Date.now()): boolean {
  return !item.mastered && new Date(item.nextReviewAt).getTime() <= nowMs;
}

export function getNextSrsStep(currentDays: number): number | 'mastered' {
  if (currentDays >= 14) return 'mastered';
  const next = SRS_STEPS.find((step) => step > currentDays);
  return next ?? 'mastered';
}

function readInitialLanguage(): Language {
  try {
    const saved = window.localStorage.getItem(LANG_STORAGE_KEY);
    if (saved === 'EN' || saved === 'DE' || saved === 'FR') {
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
  }, []);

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
  }, []);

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
  }, []);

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
  }, []);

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
  }, []);

  const removeVocabItem = useCallback((id: string) => {
    setVocabulary((prev) => {
      const next = prev.filter((item) => item.id !== id);
      writeJson(VOCAB_STORAGE_KEY, next);
      return next;
    });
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
