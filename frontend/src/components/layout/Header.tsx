import { Search, Settings, Users, X } from 'lucide-react';
import { useState } from 'react';
import { useAppStore } from '../../store/useAppStore';
import { useAuth } from '../../store/useAuth';
import type { Language } from '../../types';
import { FriendsModal } from './FriendsModal';
import { SettingsModal } from './SettingsModal';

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
  } = useAppStore();
  const { user } = useAuth();

  const [isSettingsOpen, setIsSettingsOpen] = useState(false);
  const [isFriendsOpen, setIsFriendsOpen] = useState(false);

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
                onClick={() => setIsFriendsOpen(true)}
                aria-label="Друзья"
                className="relative flex h-10 w-10 items-center justify-center rounded-lg border border-[#262626] bg-[#141414] text-[#A1A1AA] transition-colors active:scale-95 hover:text-white"
              >
                <Users className="h-4 w-4" />
                {user && (
                  <span className="absolute right-2 top-2 h-1.5 w-1.5 rounded-full bg-[#22C55E]" />
                )}
              </button>

              <button
                type="button"
                onClick={() => setIsSettingsOpen(true)}
                aria-label="Настройки и аккаунт"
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
        <SettingsModal onClose={() => setIsSettingsOpen(false)} />
      )}

      {isFriendsOpen && (
        <FriendsModal
          onClose={() => setIsFriendsOpen(false)}
          onOpenSettings={() => setIsSettingsOpen(true)}
        />
      )}
    </>
  );
}
