import { Search, Settings, Trash2, X } from 'lucide-react';
import { useState } from 'react';
import { useAppStore } from '../../store/useAppStore';
import type { Language } from '../../types';

const LANGUAGES: Language[] = ['EN', 'DE', 'FR', 'BG'];

export function Header() {
  const {
    language,
    setLanguage,
    isOnline,
    isSearchOpen,
    toggleSearch,
    searchQuery,
    setSearchQuery,
    errors,
    examHistory,
    seenQuestionIds,
    vocabulary,
    resetAllProgress,
  } = useAppStore();

  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [confirmReset, setConfirmReset] = useState(false);

  const totalItems =
    errors.length + examHistory.length + seenQuestionIds.length + vocabulary.length;

  const handleCloseSettings = () => {
    setIsSettingsOpen(false);
    setConfirmReset(false);
  };

  const handleConfirmReset = () => {
    resetAllProgress();
    setConfirmReset(false);
    setIsSettingsOpen(false);
  };

  return (
    <>
      <header className="sticky top-0 z-30 border-b border-[#262626] bg-[#0A0A0A]/95 backdrop-blur-md pt-safe">
        <div className="mx-auto max-w-md px-4 pt-3 pb-3 space-y-3">
          <div className="flex items-center justify-between gap-3">
            <div className="min-w-0">
              <h1 className="text-base font-semibold tracking-tight text-white leading-tight">
                LinguaArchive
              </h1>
              <div className="mt-0.5 flex items-center gap-1.5 text-[11px] font-medium text-[#A1A1AA]">
                <span
                  className={`h-1.5 w-1.5 rounded-full ${
                    isOnline ? 'bg-[#22C55E]' : 'bg-[#F59E0B]'
                  }`}
                />
                <span>{isOnline ? 'Online' : 'Offline mode'}</span>
              </div>
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={toggleSearch}
                aria-label={isSearchOpen ? 'Закрыть поиск' : 'Поиск правил'}
                className="flex h-10 w-10 items-center justify-center rounded-lg border border-[#262626] bg-[#141414] text-[#A1A1AA] transition-colors active:scale-95 hover:text-white"
              >
                {isSearchOpen ? <X className="h-4 w-4" /> : <Search className="h-4 w-4" />}
              </button>

              <button
                type="button"
                onClick={() => setIsSettingsOpen(true)}
                aria-label="Настройки и сброс прогресса"
                className="flex h-10 w-10 items-center justify-center rounded-lg border border-[#262626] bg-[#141414] text-[#A1A1AA] transition-colors active:scale-95 hover:text-white"
              >
                <Settings className="h-4 w-4" />
              </button>
            </div>
          </div>

          {isSearchOpen && (
            <div className="relative">
              <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-[#71717A]" />
              <input
                type="search"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Поиск по правилам, маркерам..."
                autoFocus
                className="w-full rounded-lg border border-[#262626] bg-[#1C1C1E] py-2 pl-9 pr-9 text-sm text-white placeholder:text-[#71717A] focus:border-[#52525B] focus:outline-none"
              />
              {searchQuery && (
                <button
                  type="button"
                  onClick={() => setSearchQuery('')}
                  aria-label="Очистить"
                  className="absolute right-2.5 top-1/2 -translate-y-1/2 rounded p-0.5 text-[#71717A] hover:text-white"
                >
                  <X className="h-3.5 w-3.5" />
                </button>
              )}
            </div>
          )}

          <div
            role="tablist"
            aria-label="Выбор языка"
            className="grid grid-cols-4 gap-1 rounded-lg border border-[#262626] bg-[#141414] p-1"
          >
            {LANGUAGES.map((lang) => {
              const active = language === lang;
              return (
                <button
                  key={lang}
                  type="button"
                  role="tab"
                  aria-selected={active}
                  onClick={() => setLanguage(lang)}
                  className={`rounded-md py-1.5 text-xs font-semibold tracking-wide transition-colors ${
                    active
                      ? 'bg-[#E4E4E7] text-[#0A0A0A]'
                      : 'text-[#A1A1AA] hover:text-white'
                  }`}
                >
                  {lang}
                </button>
              );
            })}
          </div>
        </div>
      </header>

      {isSettingsOpen && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label="Настройки и локальный прогресс"
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/75 p-4 backdrop-blur-sm"
          onClick={handleCloseSettings}
        >
          <div
            className="w-full max-w-sm rounded-2xl border border-[#262626] bg-[#141414] p-5 space-y-4 shadow-2xl"
            onClick={(e) => e.stopPropagation()}
          >
            <div className="flex items-start justify-between gap-3">
              <div>
                <h2 className="text-base font-semibold text-white">Локальные данные</h2>
                <p className="mt-0.5 text-xs text-[#A1A1AA]">
                  Прогресс хранится только в этом браузере (localStorage v2) и не
                  передаётся между устройствами.
                </p>
              </div>
              <button
                type="button"
                onClick={handleCloseSettings}
                aria-label="Закрыть настройки"
                className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-[#262626] bg-[#1C1C1E] text-[#A1A1AA] hover:text-white"
              >
                <X className="h-4 w-4" />
              </button>
            </div>

            <div className="grid grid-cols-2 gap-2 text-xs">
              <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2.5">
                <div className="text-[#71717A]">Ошибок в журнале</div>
                <div className="mt-0.5 font-mono text-base font-semibold text-white">
                  {errors.length}
                </div>
              </div>
              <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2.5">
                <div className="text-[#71717A]">Сессий Exams</div>
                <div className="mt-0.5 font-mono text-base font-semibold text-white">
                  {examHistory.length}
                </div>
              </div>
              <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2.5">
                <div className="text-[#71717A]">Пройдено вопросов</div>
                <div className="mt-0.5 font-mono text-base font-semibold text-white">
                  {seenQuestionIds.length}
                </div>
              </div>
              <div className="rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2.5">
                <div className="text-[#71717A]">Слов в словаре</div>
                <div className="mt-0.5 font-mono text-base font-semibold text-white">
                  {vocabulary.length}
                </div>
              </div>
            </div>

            {!confirmReset ? (
              <button
                type="button"
                disabled={totalItems === 0}
                onClick={() => setConfirmReset(true)}
                className="flex w-full items-center justify-center gap-2 rounded-xl border border-[#EF4444]/35 bg-[#EF4444]/10 py-3 text-sm font-semibold text-[#FCA5A5] transition-colors hover:bg-[#EF4444]/20 disabled:opacity-40"
              >
                <Trash2 className="h-4 w-4" />
                {totalItems === 0 ? 'Прогресс уже пуст' : 'Сбросить прогресс'}
              </button>
            ) : (
              <div className="space-y-2.5 rounded-xl border border-[#EF4444]/35 bg-[#EF4444]/10 p-3.5">
                <p className="text-xs text-[#FCA5A5] leading-relaxed">
                  Удалить весь локальный прогресс на этом устройстве (ошибки, историю
                  экзаменов, пройденные вопросы и словарь)? Действие необратимо.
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
          </div>
        </div>
      )}
    </>
  );
}
