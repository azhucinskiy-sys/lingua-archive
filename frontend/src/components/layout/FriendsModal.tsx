import { Check, Copy, Flame, Loader2, RefreshCw, Trash2, UserPlus, Users, X } from 'lucide-react';
import { useCallback, useEffect, useState, type FormEvent } from 'react';
import {
  addFriendByQuery,
  fetchFriendsList,
  removeFriendById,
} from '../../services/supabaseSync';
import { useAuth } from '../../store/useAuth';
import type { UserProfile } from '../../types';

interface FriendsModalProps {
  onClose: () => void;
  onOpenSettings: () => void;
}

function formatUpdatedAt(iso: string): string {
  const diffMs = Date.now() - new Date(iso).getTime();
  if (!Number.isFinite(diffMs) || diffMs < 60_000) return 'только что';
  const mins = Math.floor(diffMs / 60_000);
  if (mins < 60) return `${mins} мин назад`;
  const hours = Math.floor(mins / 60);
  if (hours < 24) return `${hours} ч назад`;
  const days = Math.floor(hours / 24);
  if (days < 7) return `${days} дн назад`;
  return new Date(iso).toLocaleDateString('ru-RU');
}

export function FriendsModal({ onClose, onOpenSettings }: FriendsModalProps) {
  const { isConfigured, user, profile } = useAuth();
  const [friends, setFriends] = useState<UserProfile[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [query, setQuery] = useState('');
  const [isAdding, setIsAdding] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [copiedCode, setCopiedCode] = useState(false);

  const loadFriends = useCallback(async () => {
    if (!user) return;
    setIsLoading(true);
    setErrorMsg(null);
    try {
      const list = await fetchFriendsList(user.id);
      setFriends(list);
    } catch (err) {
      setErrorMsg(
        err instanceof Error ? err.message : 'Не удалось загрузить список друзей.'
      );
    } finally {
      setIsLoading(false);
    }
  }, [user]);

  useEffect(() => {
    if (user) {
      void loadFriends();
    }
  }, [user, loadFriends]);

  const handleAddFriend = async (e: FormEvent) => {
    e.preventDefault();
    if (!user || !query.trim()) return;
    setIsAdding(true);
    setErrorMsg(null);
    try {
      const added = await addFriendByQuery(user.id, query);
      setFriends((prev) => [added, ...prev.filter((item) => item.id !== added.id)]);
      setQuery('');
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Ошибка при добавлении друга.');
    } finally {
      setIsAdding(false);
    }
  };

  const handleRemove = async (friendId: string) => {
    if (!user) return;
    setErrorMsg(null);
    try {
      await removeFriendById(user.id, friendId);
      setFriends((prev) => prev.filter((item) => item.id !== friendId));
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Не удалось удалить друга.');
    }
  };

  const handleCopyCode = async () => {
    if (!profile?.friend_code) return;
    try {
      await navigator.clipboard.writeText(profile.friend_code);
      setCopiedCode(true);
      window.setTimeout(() => setCopiedCode(false), 1800);
    } catch {
      // Ignore clipboard errors
    }
  };

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Друзья"
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm"
      onClick={onClose}
    >
      <div
        className="max-h-[90dvh] w-full max-w-sm overflow-y-auto rounded-2xl border border-[#262626] bg-[#141414] p-5 space-y-4 shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-2">
            <Users className="h-4 w-4 text-[#E4E4E7]" />
            <h2 className="text-base font-semibold text-white">Друзья</h2>
          </div>
          <div className="flex items-center gap-1.5">
            {user && (
              <button
                type="button"
                onClick={loadFriends}
                disabled={isLoading}
                aria-label="Обновить список"
                className="flex h-8 w-8 items-center justify-center rounded-lg border border-[#262626] bg-[#1C1C1E] text-[#A1A1AA] hover:text-white disabled:opacity-40"
              >
                <RefreshCw className={`h-3.5 w-3.5 ${isLoading ? 'animate-spin' : ''}`} />
              </button>
            )}
            <button
              type="button"
              onClick={onClose}
              aria-label="Закрыть друзей"
              className="flex h-8 w-8 items-center justify-center rounded-lg border border-[#262626] bg-[#1C1C1E] text-[#A1A1AA] hover:text-white"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
        </div>

        {!isConfigured || !user ? (
          <div className="space-y-3 rounded-xl border border-[#262626] bg-[#1C1C1E] p-4 text-center">
            <p className="text-xs leading-relaxed text-[#A1A1AA]">
              {isConfigured
                ? 'Войдите или зарегистрируйтесь, чтобы делиться friend_code и следить за прогрессом друзей.'
                : 'Для системы друзей подключите Supabase (VITE_SUPABASE_URL и VITE_SUPABASE_ANON_KEY).'}
            </p>
            <button
              type="button"
              onClick={() => {
                onClose();
                onOpenSettings();
              }}
              className="w-full rounded-lg bg-[#E4E4E7] py-2.5 text-xs font-semibold text-[#0A0A0A] hover:bg-white"
            >
              Открыть настройки аккаунта
            </button>
          </div>
        ) : (
          <>
            {profile?.friend_code && (
              <div className="flex items-center justify-between gap-2 rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2">
                <div>
                  <div className="text-[10px] uppercase tracking-wider text-[#71717A]">
                    Твой код
                  </div>
                  <div className="font-mono text-sm font-semibold tracking-wider text-white">
                    {profile.friend_code}
                  </div>
                </div>
                <button
                  type="button"
                  onClick={handleCopyCode}
                  className="inline-flex items-center gap-1 rounded-md border border-[#262626] bg-[#141414] px-2.5 py-1.5 text-xs font-medium text-[#E4E4E7] hover:border-[#3F3F46]"
                >
                  {copiedCode ? (
                    <>
                      <Check className="h-3.5 w-3.5 text-[#22C55E]" />
                      OK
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

            <form onSubmit={handleAddFriend} className="flex items-center gap-2">
              <input
                type="text"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder="friend_code (LA-9X2K1) или username"
                className="min-w-0 flex-1 rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2 text-xs text-white placeholder:text-[#71717A] focus:border-[#52525B] focus:outline-none"
              />
              <button
                type="submit"
                disabled={isAdding || !query.trim()}
                className="inline-flex shrink-0 items-center gap-1 rounded-lg bg-[#E4E4E7] px-3 py-2 text-xs font-semibold text-[#0A0A0A] hover:bg-white disabled:opacity-40"
              >
                {isAdding ? (
                  <Loader2 className="h-3.5 w-3.5 animate-spin" />
                ) : (
                  <UserPlus className="h-3.5 w-3.5" />
                )}
                Добавить
              </button>
            </form>

            {errorMsg && (
              <div className="rounded-lg border border-[#EF4444]/30 bg-[#EF4444]/10 px-3 py-2 text-xs text-[#FCA5A5]">
                {errorMsg}
              </div>
            )}

            <div className="space-y-2">
              {isLoading && friends.length === 0 ? (
                <div className="flex items-center justify-center gap-2 py-6 text-xs text-[#A1A1AA]">
                  <Loader2 className="h-4 w-4 animate-spin" />
                  Загрузка друзей...
                </div>
              ) : friends.length === 0 ? (
                <div className="rounded-xl border border-dashed border-[#262626] px-4 py-6 text-center text-xs text-[#71717A]">
                  Список друзей пока пуст. Добавьте друга по коду или никнейму.
                </div>
              ) : (
                friends.map((friend) => (
                  <article
                    key={friend.id}
                    className="rounded-xl border border-[#262626] bg-[#1C1C1E] p-3 space-y-2"
                  >
                    <div className="flex items-start justify-between gap-2">
                      <div className="min-w-0">
                        <div className="flex items-center gap-2">
                          <span className="truncate text-sm font-semibold text-white">
                            {friend.username}
                          </span>
                          <span className="shrink-0 rounded border border-[#262626] bg-[#141414] px-1.5 py-0.5 font-mono text-[10px] font-semibold text-[#E4E4E7]">
                            {friend.active_lang}
                          </span>
                        </div>
                        <div className="mt-0.5 text-[11px] text-[#71717A]">
                          {friend.friend_code} · обновлено {formatUpdatedAt(friend.updated_at)}
                        </div>
                      </div>
                      <button
                        type="button"
                        onClick={() => handleRemove(friend.id)}
                        aria-label={`Удалить ${friend.username}`}
                        className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md border border-[#262626] bg-[#141414] text-[#71717A] hover:border-[#EF4444]/40 hover:text-[#EF4444]"
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>

                    <div className="flex items-center gap-4 text-xs text-[#A1A1AA]">
                      <span>
                        Пройдено:{' '}
                        <span className="font-mono font-semibold text-white">
                          {friend.completed_count}
                        </span>
                      </span>
                      <span className="inline-flex items-center gap-1">
                        <Flame className="h-3.5 w-3.5 text-[#F59E0B]" />
                        <span className="font-mono font-semibold text-white">
                          {friend.streak}d
                        </span>
                      </span>
                    </div>
                  </article>
                ))
              )}
            </div>
          </>
        )}
      </div>
    </div>
  );
}
