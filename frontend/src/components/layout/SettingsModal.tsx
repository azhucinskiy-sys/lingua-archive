import { Check, Cloud, CloudOff, Copy, Loader2, LogOut, Trash2, X } from 'lucide-react';
import { useState, type FormEvent } from 'react';
import { useAppStore } from '../../store/useAppStore';
import { useAuth } from '../../store/useAuth';

interface SettingsModalProps {
  onClose: () => void;
}

export function SettingsModal({ onClose }: SettingsModalProps) {
  const {
    errors,
    examHistory,
    seenQuestionIds,
    vocabulary,
    streak,
    resetAllProgress,
  } = useAppStore();
  const { isConfigured, isLoading, user, profile, syncStatus, signIn, signUp, signOut } = useAuth();

  const [authMode, setAuthMode] = useState<'login' | 'register'>('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [username, setUsername] = useState('');
  const [authBusy, setAuthBusy] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);
  const [authMessage, setAuthMessage] = useState<string | null>(null);
  const [copiedCode, setCopiedCode] = useState(false);
  const [confirmReset, setConfirmReset] = useState(false);

  const totalItems =
    errors.length + examHistory.length + seenQuestionIds.length + vocabulary.length;

  const handleAuthSubmit = async (e: FormEvent) => {
    e.preventDefault();
    setAuthError(null);
    setAuthMessage(null);
    setAuthBusy(true);
    try {
      const result =
        authMode === 'login'
          ? await signIn(email, password)
          : await signUp(email, password, username);
      if (result.error) {
        setAuthError(result.error);
      } else if (result.message) {
        setAuthMessage(result.message);
        if (authMode === 'login') {
          setPassword('');
        }
      }
    } finally {
      setAuthBusy(false);
    }
  };

  const handleCopyCode = async () => {
    if (!profile?.friend_code) return;
    try {
      await navigator.clipboard.writeText(profile.friend_code);
      setCopiedCode(true);
      window.setTimeout(() => setCopiedCode(false), 1800);
    } catch {
      // Clipboard API may be unavailable in insecure contexts
    }
  };

  const handleConfirmReset = () => {
    resetAllProgress();
    setConfirmReset(false);
    onClose();
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Настройки и аккаунт"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        className="max-h-[90dvh] w-full max-w-sm overflow-y-auto rounded-2xl border border-[#262626] bg-[#141414] p-5 space-y-5 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-3">
          <div>
            <h2 className="text-base font-semibold text-white">Настройки и профиль</h2>
            <p className="mt-0.5 text-xs text-[#A1A1AA]">
              Аккаунт Supabase и локальное хранилище
            </p>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Закрыть настройки"
            className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-[#262626] bg-[#1C1C1E] text-[#A1A1AA] hover:text-white"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        {/* Account Section */}
        <section className="space-y-3 rounded-xl border border-[#262626] bg-[#1C1C1E]/60 p-3.5">
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-[#A1A1AA]">
              Аккаунт
            </h3>
            {isConfigured && user ? (
              <span className="inline-flex items-center gap-1 text-[11px] font-medium text-[#A1A1AA]">
                {syncStatus === 'syncing' ? (
                  <>
                    <Loader2 className="h-3 w-3 animate-spin text-[#F59E0B]" />
                    Синхронизация...
                  </>
                ) : syncStatus === 'error' ? (
                  <>
                    <CloudOff className="h-3 w-3 text-[#EF4444]" />
                    Ошибка синка
                  </>
                ) : (
                  <>
                    <Cloud className="h-3 w-3 text-[#22C55E]" />
                    Синхронизировано
                  </>
                )}
              </span>
            ) : null}
          </div>

          {!isConfigured ? (
            <p className="text-xs leading-relaxed text-[#A1A1AA]">
              Supabase не подключён. Приложение безопасно работает в локальном режиме.
              Чтобы включить синхронизацию и друзей, добавьте{' '}
              <span className="font-mono text-[#E4E4E7]">VITE_SUPABASE_URL</span> и{' '}
              <span className="font-mono text-[#E4E4E7]">VITE_SUPABASE_ANON_KEY</span>.
            </p>
          ) : isLoading ? (
            <div className="flex items-center gap-2 py-2 text-xs text-[#A1A1AA]">
              <Loader2 className="h-4 w-4 animate-spin" />
              Проверка сессии...
            </div>
          ) : user ? (
            <div className="space-y-3">
              <div>
                <div className="text-sm font-semibold text-white">
                  {profile?.username || user.email?.split('@')[0] || 'Пользователь'}
                </div>
                <div className="text-xs text-[#A1A1AA]">{user.email}</div>
              </div>

              {profile?.friend_code && (
                <div className="flex items-center justify-between gap-2 rounded-lg border border-[#262626] bg-[#141414] px-3 py-2">
                  <div>
                    <div className="text-[10px] uppercase tracking-wider text-[#71717A]">
                      Твой friend_code
                    </div>
                    <div className="font-mono text-sm font-semibold tracking-wider text-white">
                      {profile.friend_code}
                    </div>
                  </div>
                  <button
                    type="button"
                    onClick={handleCopyCode}
                    className="inline-flex items-center gap-1 rounded-md border border-[#262626] bg-[#1C1C1E] px-2.5 py-1.5 text-xs font-medium text-[#E4E4E7] hover:border-[#3F3F46]"
                  >
                    {copiedCode ? (
                      <>
                        <Check className="h-3.5 w-3.5 text-[#22C55E]" />
                        Скопировано
                      </>
                    ) : (
                      <>
                        <Copy className="h-3.5 w-3.5" />
                        Копировать
                      </>
                    )}
                  </button>
                </div>
              )}

              <button
                type="button"
                onClick={signOut}
                className="flex w-full items-center justify-center gap-1.5 rounded-lg border border-[#262626] bg-[#141414] py-2 text-xs font-semibold text-[#E4E4E7] transition-colors hover:border-[#3F3F46]"
              >
                <LogOut className="h-3.5 w-3.5" />
                Выйти
              </button>
            </div>
          ) : (
            <form onSubmit={handleAuthSubmit} className="space-y-2.5">
              <div className="grid grid-cols-2 gap-1 rounded-lg border border-[#262626] bg-[#141414] p-1">
                <button
                  type="button"
                  onClick={() => {
                    setAuthMode('login');
                    setAuthError(null);
                    setAuthMessage(null);
                  }}
                  className={`rounded-md py-1.5 text-xs font-semibold transition-colors ${
                    authMode === 'login'
                      ? 'bg-[#E4E4E7] text-[#0A0A0A]'
                      : 'text-[#A1A1AA] hover:text-white'
                  }`}
                >
                  Вход
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setAuthMode('register');
                    setAuthError(null);
                    setAuthMessage(null);
                  }}
                  className={`rounded-md py-1.5 text-xs font-semibold transition-colors ${
                    authMode === 'register'
                      ? 'bg-[#E4E4E7] text-[#0A0A0A]'
                      : 'text-[#A1A1AA] hover:text-white'
                  }`}
                >
                  Регистрация
                </button>
              </div>

              {authMode === 'register' && (
                <input
                  type="text"
                  required
                  value={username}
                  onChange={(e) => setUsername(e.target.value)}
                  placeholder="Никнейм"
                  className="w-full rounded-lg border border-[#262626] bg-[#141414] px-3 py-2 text-xs text-white placeholder:text-[#71717A] focus:border-[#52525B] focus:outline-none"
                />
              )}

              <input
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Email"
                autoComplete="email"
                className="w-full rounded-lg border border-[#262626] bg-[#141414] px-3 py-2 text-xs text-white placeholder:text-[#71717A] focus:border-[#52525B] focus:outline-none"
              />

              <input
                type="password"
                required
                minLength={6}
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="Пароль (от 6 символов)"
                autoComplete={authMode === 'login' ? 'current-password' : 'new-password'}
                className="w-full rounded-lg border border-[#262626] bg-[#141414] px-3 py-2 text-xs text-white placeholder:text-[#71717A] focus:border-[#52525B] focus:outline-none"
              />

              {authError && (
                <div className="rounded-lg border border-[#EF4444]/30 bg-[#EF4444]/10 px-3 py-2 text-xs text-[#FCA5A5]">
                  {authError}
                </div>
              )}

              {authMessage && (
                <div className="rounded-lg border border-[#22C55E]/30 bg-[#22C55E]/10 px-3 py-2 text-xs text-[#86EFAC]">
                  {authMessage}
                </div>
              )}

              <button
                type="submit"
                disabled={authBusy}
                className="flex w-full items-center justify-center gap-2 rounded-lg bg-[#E4E4E7] py-2.5 text-xs font-semibold text-[#0A0A0A] transition-colors hover:bg-white disabled:opacity-50"
              >
                {authBusy ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : null}
                {authMode === 'login' ? 'Войти' : 'Создать аккаунт'}
              </button>
            </form>
          )}
        </section>

        {/* Local Progress Section */}
        <section className="space-y-3">
          <div className="space-y-0.5">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-[#A1A1AA]">
              Локальные данные
            </h3>
            <p className="text-[11px] text-[#71717A]">
              Хранятся в этом браузере (localStorage v2).
            </p>
          </div>

          <div className="grid grid-cols-2 gap-2 text-xs">
            <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2">
              <div className="text-[#71717A]">Пройдено вопросов</div>
              <div className="mt-0.5 font-mono text-base font-semibold text-white">
                {seenQuestionIds.length}
              </div>
            </div>
            <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2">
              <div className="text-[#71717A]">Серия дней (streak)</div>
              <div className="mt-0.5 font-mono text-base font-semibold text-white">
                {streak}d
              </div>
            </div>
            <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2">
              <div className="text-[#71717A]">Ошибок в журнале</div>
              <div className="mt-0.5 font-mono text-base font-semibold text-white">
                {errors.length}
              </div>
            </div>
            <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2">
              <div className="text-[#71717A]">Слов в словаре</div>
              <div className="mt-0.5 font-mono text-base font-semibold text-white">
                {vocabulary.length}
              </div>
            </div>
          </div>

          {!confirmReset ? (
            <button
              type="button"
              disabled={totalItems === 0 && streak === 0}
              onClick={() => setConfirmReset(true)}
              className="flex w-full items-center justify-center gap-2 rounded-xl border border-[#EF4444]/35 bg-[#EF4444]/10 py-2.5 text-xs font-semibold text-[#FCA5A5] transition-colors hover:bg-[#EF4444]/20 disabled:opacity-40"
            >
              <Trash2 className="h-3.5 w-3.5" />
              {totalItems === 0 && streak === 0 ? 'Прогресс уже пуст' : 'Сбросить прогресс'}
            </button>
          ) : (
            <div className="space-y-2.5 rounded-xl border border-[#EF4444]/35 bg-[#EF4444]/10 p-3">
              <p className="text-xs leading-relaxed text-[#FCA5A5]">
                Удалить весь локальный прогресс на этом устройстве? Действие необратимо.
              </p>
              <div className="grid grid-cols-2 gap-2">
                <button
                  type="button"
                  onClick={() => setConfirmReset(false)}
                  className="rounded-lg border border-[#262626] bg-[#1C1C1E] py-2 text-xs font-semibold text-[#E4E4E7] hover:border-[#3F3F46]"
                >
                  Отмена
                </button>
                <button
                  type="button"
                  onClick={handleConfirmReset}
                  className="rounded-lg bg-[#EF4444] py-2 text-xs font-semibold text-white hover:bg-[#DC2626]"
                >
                  Подтвердить сброс
                </button>
              </div>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
