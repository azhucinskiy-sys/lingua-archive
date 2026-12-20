import type { User } from '@supabase/supabase-js';
import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
  type ReactNode,
} from 'react';
import { isSupabaseConfigured, supabase } from '../lib/supabase';
import { fetchOrCreateProfile, syncProfileProgress } from '../services/supabaseSync';
import type { SyncStatus, UserProfile } from '../types';
import { useAppStore } from './useAppStore';

interface AuthResult {
  error?: string;
  message?: string;
}

interface AuthContextValue {
  isConfigured: boolean;
  isLoading: boolean;
  user: User | null;
  profile: UserProfile | null;
  syncStatus: SyncStatus;
  signIn: (email: string, password: string) => Promise<AuthResult>;
  signUp: (email: string, password: string, username: string) => Promise<AuthResult>;
  signOut: () => Promise<void>;
  refreshProfile: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: ReactNode }) {
  const { language, seenQuestionIds, errors, streak, setAccountScope } = useAppStore();
  const [isLoading, setIsLoading] = useState(isSupabaseConfigured);
  const [user, setUser] = useState<User | null>(null);
  const [profile, setProfile] = useState<UserProfile | null>(null);
  const [syncStatus, setSyncStatus] = useState<SyncStatus>('idle');

  const activeErrorsCount = useMemo(
    () => errors.filter((item) => !item.mastered).length,
    [errors]
  );

  useEffect(() => {
    setAccountScope(user?.id ?? null);
  }, [user?.id, setAccountScope]);

  const progressRef = useRef({
    completed_count: seenQuestionIds.length,
    streak,
    errors_count: activeErrorsCount,
    active_lang: language,
  });
  progressRef.current = {
    completed_count: seenQuestionIds.length,
    streak,
    errors_count: activeErrorsCount,
    active_lang: language,
  };

  const hasSyncedInitialRef = useRef<string | null>(null);

  const loadProfileForUser = useCallback(async (authUser: User, explicitUsername?: string) => {
    const email = authUser.email ?? '';
    const metaUsername =
      explicitUsername ||
      (typeof authUser.user_metadata?.username === 'string'
        ? authUser.user_metadata.username
        : undefined);
    const loaded = await fetchOrCreateProfile({
      id: authUser.id,
      email,
      username: metaUsername,
      progress: progressRef.current,
    });
    setProfile(loaded);
    hasSyncedInitialRef.current = authUser.id;
    return loaded;
  }, []);

  useEffect(() => {
    if (!supabase) {
      setIsLoading(false);
      return;
    }

    let active = true;

    supabase.auth
      .getSession()
      .then(async ({ data }) => {
        if (!active) return;
        const sessionUser = data.session?.user ?? null;
        setUser(sessionUser);
        if (sessionUser) {
          try {
            await loadProfileForUser(sessionUser);
          } catch {
            // Keep app usable even if profile table isn't ready yet
          }
        }
      })
      .finally(() => {
        if (active) setIsLoading(false);
      });

    const { data: listener } = supabase.auth.onAuthStateChange((_event, session) => {
      if (!active) return;
      const nextUser = session?.user ?? null;
      setUser(nextUser);
      if (!nextUser) {
        setProfile(null);
        setSyncStatus('idle');
        hasSyncedInitialRef.current = null;
        return;
      }
      if (hasSyncedInitialRef.current !== nextUser.id) {
        loadProfileForUser(nextUser).catch(() => {
          // Ignore transient fetch errors
        });
      }
    });

    return () => {
      active = false;
      listener.subscription.unsubscribe();
    };
  }, [loadProfileForUser]);

  // Debounced sync of progress to public.profiles whenever local progress changes
  useEffect(() => {
    if (!supabase || !user || hasSyncedInitialRef.current !== user.id) return;

    const timer = window.setTimeout(async () => {
      setSyncStatus('syncing');
      try {
        const updated = await syncProfileProgress(user.id, {
          completed_count: seenQuestionIds.length,
          streak,
          errors_count: activeErrorsCount,
          active_lang: language,
        });
        setProfile(updated);
        setSyncStatus('synced');
      } catch {
        setSyncStatus('error');
      }
    }, 1500);

    return () => window.clearTimeout(timer);
  }, [user, seenQuestionIds.length, activeErrorsCount, streak, language]);

  const signIn = useCallback(
    async (email: string, password: string): Promise<AuthResult> => {
      if (!supabase) {
        return { error: 'Supabase не настроен. Задайте VITE_SUPABASE_URL и VITE_SUPABASE_ANON_KEY.' };
      }
      const { data, error } = await supabase.auth.signInWithPassword({
        email: email.trim(),
        password,
      });
      if (error) {
        return { error: error.message };
      }
      if (data.user) {
        setUser(data.user);
        try {
          await loadProfileForUser(data.user);
          setSyncStatus('synced');
        } catch (profileErr) {
          return {
            error:
              profileErr instanceof Error
                ? profileErr.message
                : 'Вход выполнен, но профиль не загрузился.',
          };
        }
      }
      return { message: 'Вход выполнен.' };
    },
    [loadProfileForUser]
  );

  const signUp = useCallback(
    async (email: string, password: string, username: string): Promise<AuthResult> => {
      if (!supabase) {
        return { error: 'Supabase не настроен. Задайте VITE_SUPABASE_URL и VITE_SUPABASE_ANON_KEY.' };
      }
      const cleanName = username.trim();
      if (!cleanName) {
        return { error: 'Укажите никнейм.' };
      }

      const { data, error } = await supabase.auth.signUp({
        email: email.trim(),
        password,
        options: {
          data: { username: cleanName },
        },
      });
      if (error) {
        return { error: error.message };
      }

      if (data.session && data.user) {
        setUser(data.user);
        try {
          await loadProfileForUser(data.user, cleanName);
          setSyncStatus('synced');
        } catch (profileErr) {
          return {
            error:
              profileErr instanceof Error
                ? profileErr.message
                : 'Аккаунт создан, но не удалось создать строку в public.profiles.',
          };
        }
        return { message: 'Аккаунт создан и подключён.' };
      }

      return {
        message: 'Проверьте почту для подтверждения аккаунта, затем войдите.',
      };
    },
    [loadProfileForUser]
  );

  const signOut = useCallback(async () => {
    if (!supabase) return;
    await supabase.auth.signOut();
    setUser(null);
    setProfile(null);
    setSyncStatus('idle');
    hasSyncedInitialRef.current = null;
  }, []);

  const refreshProfile = useCallback(async () => {
    if (!supabase || !user) return;
    try {
      await loadProfileForUser(user);
    } catch {
      // Ignore refresh error
    }
  }, [loadProfileForUser, user]);

  const value = useMemo<AuthContextValue>(
    () => ({
      isConfigured: isSupabaseConfigured,
      isLoading,
      user,
      profile,
      syncStatus,
      signIn,
      signUp,
      signOut,
      refreshProfile,
    }),
    [isLoading, user, profile, syncStatus, signIn, signUp, signOut, refreshProfile]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return ctx;
}
