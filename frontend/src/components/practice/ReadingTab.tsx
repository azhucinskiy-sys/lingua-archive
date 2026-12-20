import { Bookmark, Check, Trash2, X } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import { READING_BY_LANGUAGE } from '../../data/reading';
import { useAppStore } from '../../store/useAppStore';

function cleanToken(raw: string): string {
  return raw.replace(/^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu, '').toLowerCase();
}

function lookupGlossary(
  glossary: Record<string, { translation: string; partOfSpeech: string }>,
  key: string
): { key: string; entry?: { translation: string; partOfSpeech: string } } {
  if (!key) return { key };
  if (glossary[key]) return { key, entry: glossary[key] };
  const parts = key.split(/['’]/);
  if (parts.length > 1) {
    const stem = parts[parts.length - 1];
    if (stem && glossary[stem]) {
      return { key: stem, entry: glossary[stem] };
    }
  }
  return { key };
}

interface ReadingTabProps {
  onOpenVocabTab?: () => void;
}

export function ReadingTab({ onOpenVocabTab }: ReadingTabProps) {
  const { language, vocabulary, addVocabItem, removeVocabItem } = useAppStore();
  const passages = READING_BY_LANGUAGE[language];
  const [selectedId, setSelectedId] = useState(passages[0].id);
  const [selectedWord, setSelectedWord] = useState<{ raw: string; key: string } | null>(null);
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [showVocab, setShowVocab] = useState(false);
  const [showTranslation, setShowTranslation] = useState(false);

  useEffect(() => {
    setSelectedId(passages[0].id);
    setSelectedWord(null);
    setAnswers({});
    setShowVocab(false);
    setShowTranslation(false);
  }, [language, passages]);

  const activePassage = useMemo(
    () => passages.find((p) => p.id === selectedId) ?? passages[0],
    [passages, selectedId]
  );

  const langVocab = useMemo(
    () => vocabulary.filter((item) => item.language === language),
    [vocabulary, language]
  );

  const selectedLookup = selectedWord
    ? lookupGlossary(activePassage.glossary, selectedWord.key)
    : undefined;
  const selectedEntry = selectedLookup?.entry;
  const selectedSaveKey = selectedLookup?.key ?? selectedWord?.key ?? '';

  const isSaved = selectedWord
    ? langVocab.some((item) => item.word.toLowerCase() === selectedSaveKey)
    : false;

  const handleSaveWord = () => {
    if (!selectedWord || !selectedSaveKey) return;
    addVocabItem({
      language,
      word: selectedSaveKey,
      translation: selectedEntry?.translation ?? 'Добавить перевод',
      partOfSpeech: selectedEntry?.partOfSpeech ?? 'word',
      context: activePassage.title,
      level: activePassage.level,
    });
  };

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between gap-2">
        <div className="no-scrollbar flex items-center gap-2 overflow-x-auto pb-0.5">
          {passages.map((passage) => {
            const active = passage.id === activePassage.id;
            return (
              <button
                key={passage.id}
                type="button"
                onClick={() => {
                  setSelectedId(passage.id);
                  setSelectedWord(null);
                  setAnswers({});
                  setShowTranslation(false);
                }}
                className={`shrink-0 rounded-full px-3 py-1.5 text-xs transition-colors ${
                  active
                    ? 'bg-[#E4E4E7] font-semibold text-[#0A0A0A]'
                    : 'border border-[#262626] bg-[#141414] font-medium text-[#A1A1AA] hover:text-white'
                }`}
              >
                {passage.level} · {passage.sourceTag.split(' ')[0]}
              </button>
            );
          })}
        </div>

        <button
          type="button"
          onClick={() => setShowVocab((prev) => !prev)}
          className="inline-flex shrink-0 items-center gap-1 rounded-full border border-[#262626] bg-[#141414] px-3 py-1.5 text-xs font-medium text-[#E4E4E7] hover:border-[#3F3F46]"
        >
          <Bookmark className="h-3.5 w-3.5" />
          <span className="font-mono">{langVocab.length}</span>
        </button>
      </div>

      {showVocab && (
        <section className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-2.5">
          <div className="flex items-center justify-between gap-2">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-[#A1A1AA]">
              Словарь · {language} ({langVocab.length})
            </h3>
            <div className="flex items-center gap-2">
              {onOpenVocabTab && (
                <button
                  type="button"
                  onClick={onOpenVocabTab}
                  className="rounded-md bg-[#E4E4E7] px-2.5 py-1 text-[11px] font-semibold text-[#0A0A0A] hover:bg-white"
                >
                  Учить в карточках
                </button>
              )}
              <button
                type="button"
                onClick={() => setShowVocab(false)}
                className="text-[#71717A] hover:text-white"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          </div>
          {langVocab.length === 0 ? (
            <p className="text-xs text-[#71717A]">
              Нажмите на любое слово в тексте, чтобы сохранить его в словарь.
            </p>
          ) : (
            <div className="space-y-1.5">
              {langVocab.map((item) => (
                <div
                  key={item.id}
                  className="flex items-center justify-between gap-2 rounded-lg border border-[#262626] bg-[#1C1C1E] px-3 py-2 text-xs"
                >
                  <div className="min-w-0">
                    <span className="font-mono font-semibold text-white">{item.word}</span>{' '}
                    <span className="text-[11px] text-[#71717A]">({item.partOfSpeech})</span>
                    <div className="text-[#A1A1AA] truncate">{item.translation}</div>
                  </div>
                  <button
                    type="button"
                    onClick={() => removeVocabItem(item.id)}
                    aria-label="Удалить слово"
                    className="p-1 text-[#71717A] hover:text-[#EF4444]"
                  >
                    <Trash2 className="h-3.5 w-3.5" />
                  </button>
                </div>
              ))}
            </div>
          )}
        </section>
      )}

      <article className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-3">
        <div className="flex items-start justify-between gap-2">
          <div>
            <h3 className="text-base font-semibold text-white leading-snug">
              {activePassage.title}
            </h3>
            <p className="text-[11px] text-[#71717A]">
              {activePassage.sourceTag} · нажмите на слово для перевода
            </p>
          </div>
          <span className="shrink-0 rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 font-mono text-[11px] text-[#E4E4E7]">
            {activePassage.level}
          </span>
        </div>

        <div className="space-y-3 text-sm text-[#E4E4E7] leading-relaxed">
          {activePassage.paragraphs.map((paragraph, pIdx) => (
            <p key={pIdx} className="flex flex-wrap gap-x-1 gap-y-0.5">
              {paragraph.split(' ').map((token, wIdx) => {
                const key = cleanToken(token);
                const hasGlossary = Boolean(lookupGlossary(activePassage.glossary, key).entry);
                const isSelected = selectedWord?.key === key && key.length > 0;
                return (
                  <button
                    key={`${pIdx}-${wIdx}`}
                    type="button"
                    onClick={() => key && setSelectedWord({ raw: token, key })}
                    className={`rounded px-0.5 text-left transition-colors ${
                      isSelected
                        ? 'bg-[#E4E4E7] text-[#0A0A0A] font-medium'
                        : hasGlossary
                          ? 'underline decoration-[#52525B] decoration-dotted underline-offset-4 hover:bg-[#1C1C1E]'
                          : 'hover:bg-[#1C1C1E]'
                    }`}
                  >
                    {token}
                  </button>
                );
              })}
            </p>
          ))}
        </div>

        {selectedWord && (
          <div className="flex items-center justify-between gap-3 rounded-lg border border-[#3F3F46] bg-[#1C1C1E] p-3">
            <div className="min-w-0 space-y-0.5">
              <div className="flex items-center gap-2">
                <span className="font-mono text-sm font-semibold text-white">
                  {selectedSaveKey || selectedWord.key}
                </span>
                {selectedEntry && (
                  <span className="rounded border border-[#262626] bg-[#141414] px-1.5 py-0.5 font-mono text-[10px] text-[#A1A1AA]">
                    {selectedEntry.partOfSpeech}
                  </span>
                )}
              </div>
              <div className="text-xs text-[#A1A1AA]">
                {selectedEntry
                  ? selectedEntry.translation
                  : 'Нет в оффлайн-глоссарии текста — можно сохранить в словарь.'}
              </div>
            </div>

            <div className="flex shrink-0 items-center gap-1.5">
              <button
                type="button"
                disabled={isSaved}
                onClick={handleSaveWord}
                className={`inline-flex items-center gap-1 rounded-lg px-2.5 py-1.5 text-xs font-semibold transition-colors ${
                  isSaved
                    ? 'border border-[#22C55E]/30 bg-[#22C55E]/10 text-[#86EFAC]'
                    : 'bg-[#E4E4E7] text-[#0A0A0A] hover:bg-white'
                }`}
              >
                {isSaved ? (
                  <>
                    <Check className="h-3.5 w-3.5" />
                    В словаре
                  </>
                ) : (
                  'В словарь'
                )}
              </button>
              <button
                type="button"
                onClick={() => setSelectedWord(null)}
                aria-label="Закрыть подсказку"
                className="p-1 text-[#71717A] hover:text-white"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          </div>
        )}
        {activePassage.translation && activePassage.translation.length > 0 && (
          <div className="border-t border-[#262626] pt-3 space-y-2">
            <button
              type="button"
              onClick={() => setShowTranslation((prev) => !prev)}
              className="text-xs font-medium text-[#A1A1AA] underline underline-offset-4 hover:text-white"
            >
              {showTranslation ? 'Скрыть перевод' : 'Показать перевод'}
            </button>
            {showTranslation && (
              <div className="space-y-2 rounded-lg border border-[#262626] bg-[#1C1C1E] p-3 text-xs text-[#A1A1AA] leading-relaxed">
                {activePassage.translation.map((line, tIdx) => (
                  <p key={tIdx}>{line}</p>
                ))}
              </div>
            )}
          </div>
        )}
      </article>

      <section className="space-y-3">
        <h3 className="px-0.5 text-xs font-semibold uppercase tracking-wider text-[#A1A1AA]">
          Проверка понимания ({activePassage.questions.length})
        </h3>

        {activePassage.questions.map((q, idx) => {
          const picked = answers[q.id];
          const isCorrect = picked === q.correctAnswer;
          return (
            <article
              key={q.id}
              className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-2.5"
            >
              <p className="text-xs font-medium text-white leading-snug">
                {idx + 1}. {q.prompt}
              </p>

              <div className={q.type === 'tfng' ? 'grid grid-cols-3 gap-1.5' : 'space-y-1.5'}>
                {q.options.map((option) => {
                  const chosen = picked === option;
                  const right = option === q.correctAnswer;
                  let style =
                    'border-[#262626] bg-[#1C1C1E] text-[#E4E4E7] hover:border-[#3F3F46]';
                  if (picked) {
                    if (right) {
                      style = 'border-[#22C55E]/40 bg-[#22C55E]/15 text-[#86EFAC]';
                    } else if (chosen) {
                      style = 'border-[#EF4444]/40 bg-[#EF4444]/15 text-[#FCA5A5]';
                    } else {
                      style = 'border-[#262626] bg-[#1C1C1E]/50 text-[#71717A]';
                    }
                  }
                  return (
                    <button
                      key={option}
                      type="button"
                      onClick={() => setAnswers((prev) => ({ ...prev, [q.id]: option }))}
                      className={`rounded-lg border px-2.5 py-2 text-xs font-medium transition-colors ${
                        q.type === 'tfng' ? 'text-center' : 'w-full text-left'
                      } ${style}`}
                    >
                      {option}
                    </button>
                  );
                })}
              </div>

              {picked && (
                <div
                  className={`rounded-lg border px-3 py-2 text-[11px] leading-snug ${
                    isCorrect
                      ? 'border-[#22C55E]/25 bg-[#22C55E]/10 text-[#86EFAC]'
                      : 'border-[#EF4444]/25 bg-[#EF4444]/10 text-[#FCA5A5]'
                  }`}
                >
                  {isCorrect ? '✓ Верно. ' : `✗ Верный ответ: ${q.correctAnswer}. `}
                  <span className="text-[#E4E4E7]/90">{q.explanation}</span>
                </div>
              )}
            </article>
          );
        })}
      </section>
    </div>
  );
}
