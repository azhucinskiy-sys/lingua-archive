import { AlertTriangle, Loader2, Mic, Pause, Play, RotateCcw, Sparkles, Square } from 'lucide-react';
import { useEffect, useMemo, useRef, useState } from 'react';
import { SPEAKING_CARDS_BY_LANGUAGE } from '../../data/practice/tasks';
import { evaluateSpeaking, transcribeSpeakingAudio } from '../../services/api';
import { useAppStore } from '../../store/useAppStore';
import type { Language, SpeakingFeedback } from '../../types';

const SPEECH_LOCALES: Record<Language, string> = {
  EN: 'en-US',
  DE: 'de-DE',
  FR: 'fr-FR',
  BG: 'bg-BG',
};

interface BrowserSpeechRecognition {
  lang: string;
  continuous: boolean;
  interimResults: boolean;
  onresult: ((event: { results: ArrayLike<{ 0: { transcript: string } }> }) => void) | null;
  onerror: ((event: { error: string }) => void) | null;
  onend: (() => void) | null;
  start: () => void;
  stop: () => void;
}

type SpeechCtor = new () => BrowserSpeechRecognition;

function getSpeechRecognitionCtor(): SpeechCtor | null {
  const win = window as unknown as {
    SpeechRecognition?: SpeechCtor;
    webkitSpeechRecognition?: SpeechCtor;
  };
  return win.SpeechRecognition ?? win.webkitSpeechRecognition ?? null;
}

function formatClock(totalSeconds: number): string {
  const safe = Math.max(0, totalSeconds);
  return `${String(Math.floor(safe / 60)).padStart(2, '0')}:${String(safe % 60).padStart(2, '0')}`;
}

export function SpeakingTab({ whisperAvailable }: { whisperAvailable: boolean }) {
  const { language, addError } = useAppStore();
  const cards = SPEAKING_CARDS_BY_LANGUAGE[language];
  const [selectedId, setSelectedId] = useState(cards[0].id);
  const [prepLeft, setPrepLeft] = useState(cards[0].prepSeconds);
  const [prepRunning, setPrepRunning] = useState(false);
  const [isRecording, setIsRecording] = useState(false);
  const [isTranscribing, setIsTranscribing] = useState(false);
  const [isEvaluating, setIsEvaluating] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [feedback, setFeedback] = useState<SpeakingFeedback | null>(null);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const chunksRef = useRef<Blob[]>([]);
  const speechRef = useRef<BrowserSpeechRecognition | null>(null);

  useEffect(() => {
    setSelectedId(cards[0].id);
    setPrepLeft(cards[0].prepSeconds);
    setPrepRunning(false);
    setTranscript('');
    setFeedback(null);
    setErrorMsg(null);
    stopRecording();
  }, [language, cards]);

  useEffect(() => {
    if (!prepRunning) return;
    const id = window.setInterval(() => {
      setPrepLeft((prev) => {
        if (prev <= 1) {
          setPrepRunning(false);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => window.clearInterval(id);
  }, [prepRunning]);

  const activeCard = useMemo(
    () => cards.find((c) => c.id === selectedId) ?? cards[0],
    [cards, selectedId]
  );

  function stopRecording() {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== 'inactive') {
      mediaRecorderRef.current.stop();
    }
    mediaRecorderRef.current = null;
    if (speechRef.current) {
      speechRef.current.stop();
      speechRef.current = null;
    }
    setIsRecording(false);
  }

  const startRecording = async () => {
    setErrorMsg(null);
    if (whisperAvailable && typeof MediaRecorder !== 'undefined' && navigator.mediaDevices) {
      try {
        const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
        const recorder = new MediaRecorder(stream);
        chunksRef.current = [];
        recorder.ondataavailable = (ev) => {
          if (ev.data.size > 0) chunksRef.current.push(ev.data);
        };
        recorder.onstop = async () => {
          stream.getTracks().forEach((track) => track.stop());
          const blob = new Blob(chunksRef.current, { type: 'audio/webm' });
          if (blob.size === 0) return;
          setIsTranscribing(true);
          try {
            const res = await transcribeSpeakingAudio(blob, language);
            setTranscript(res.transcript);
          } catch (err) {
            setErrorMsg(
              err instanceof Error ? err.message : 'Ошибка транскрипции через Whisper.'
            );
          } finally {
            setIsTranscribing(false);
          }
        };
        mediaRecorderRef.current = recorder;
        recorder.start();
        setIsRecording(true);
        return;
      } catch {
        setErrorMsg('Не удалось получить доступ к микрофону для записи.');
        return;
      }
    }

    const SpeechCtor = getSpeechRecognitionCtor();
    if (!SpeechCtor) {
      setErrorMsg(
        'Ни faster-whisper, ни Web Speech API недоступны в этом браузере. Введите текст вручную ниже.'
      );
      return;
    }

    const recognition = new SpeechCtor();
    recognition.lang = SPEECH_LOCALES[language];
    recognition.continuous = true;
    recognition.interimResults = true;
    recognition.onresult = (event) => {
      const pieces: string[] = [];
      for (let i = 0; i < event.results.length; i += 1) {
        pieces.push(event.results[i][0].transcript);
      }
      setTranscript(pieces.join(' ').trim());
    };
    recognition.onerror = () => {
      setErrorMsg('Ошибка распознавания речи. Попробуйте снова или введите текст вручную.');
      setIsRecording(false);
    };
    recognition.onend = () => setIsRecording(false);
    speechRef.current = recognition;
    recognition.start();
    setIsRecording(true);
  };

  const handleEvaluate = async () => {
    if (transcript.trim().length < 3) {
      setErrorMsg('Сначала запишите или введите ответ.');
      return;
    }
    setIsEvaluating(true);
    setErrorMsg(null);
    try {
      const result = await evaluateSpeaking({
        language,
        cardId: activeCard.id,
        question: activeCard.question,
        transcript: transcript.trim(),
      });
      setFeedback(result);

      for (const err of result.grammarErrors) {
        addError({
          language,
          source: 'speaking',
          category: err.category || activeCard.exam,
          prompt: activeCard.question,
          userAnswer: err.wrong,
          correctAnswer: err.right,
          explanation: err.explanation,
        });
      }
    } catch (err) {
      setErrorMsg(
        err instanceof Error ? err.message : 'Бэкенд или Ollama недоступны.'
      );
    } finally {
      setIsEvaluating(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="no-scrollbar flex items-center gap-2 overflow-x-auto pb-0.5">
        {cards.map((card) => {
          const active = card.id === activeCard.id;
          return (
            <button
              key={card.id}
              type="button"
              onClick={() => {
                setSelectedId(card.id);
                setPrepLeft(card.prepSeconds);
                setPrepRunning(false);
                setFeedback(null);
              }}
              className={`shrink-0 rounded-full px-3.5 py-1.5 text-xs transition-colors ${
                active
                  ? 'bg-[#E4E4E7] font-semibold text-[#0A0A0A]'
                  : 'border border-[#262626] bg-[#141414] font-medium text-[#A1A1AA] hover:text-white'
              }`}
            >
              {card.exam}
            </button>
          );
        })}
      </div>

      <article className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-3">
        <div className="flex items-center justify-between gap-2">
          <span className="text-xs font-medium text-[#A1A1AA]">{activeCard.exam}</span>
          <span className="rounded-md border border-[#262626] bg-[#1C1C1E] px-2 py-0.5 font-mono text-[11px] text-[#E4E4E7]">
            {activeCard.level}
          </span>
        </div>

        <h3 className="text-sm font-semibold text-white leading-snug">{activeCard.question}</h3>

        <ul className="space-y-1 text-xs text-[#A1A1AA]">
          {activeCard.bullets.map((item) => (
            <li key={item} className="flex items-center gap-2">
              <span className="h-1 w-1 rounded-full bg-[#71717A]" />
              <span>{item}</span>
            </li>
          ))}
        </ul>

        <div className="flex items-center justify-between border-t border-[#262626] pt-2.5 text-xs">
          <span className="text-[#A1A1AA]">
            Подготовка:{' '}
            <span className={`font-mono font-semibold ${prepLeft < 15 ? 'text-[#F59E0B]' : 'text-white'}`}>
              {formatClock(prepLeft)}
            </span>
          </span>
          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => setPrepRunning((prev) => !prev)}
              className="inline-flex items-center gap-1 rounded-md border border-[#262626] bg-[#1C1C1E] px-2.5 py-1 text-[11px] text-[#E4E4E7]"
            >
              {prepRunning ? <Pause className="h-3 w-3" /> : <Play className="h-3 w-3" />}
              {prepRunning ? 'Пауза' : 'Старт'}
            </button>
            <button
              type="button"
              onClick={() => {
                setPrepRunning(false);
                setPrepLeft(activeCard.prepSeconds);
              }}
              aria-label="Сбросить таймер подготовки"
              className="flex h-6 w-6 items-center justify-center rounded-md border border-[#262626] bg-[#1C1C1E] text-[#A1A1AA] hover:text-white"
            >
              <RotateCcw className="h-3 w-3" />
            </button>
          </div>
        </div>
      </article>

      <div className="flex items-center justify-between gap-3 rounded-xl border border-[#262626] bg-[#141414] p-3.5">
        <div className="space-y-0.5">
          <div className="text-xs font-semibold text-white">
            {isRecording
              ? 'Идет запись...'
              : isTranscribing
                ? 'Транскрипция Whisper...'
                : 'Запись ответа'}
          </div>
          <div className="text-[11px] text-[#71717A]">
            Движок: {whisperAvailable ? 'faster-whisper (local)' : 'Web Speech API fallback'}
          </div>
        </div>

        <button
          type="button"
          disabled={isTranscribing}
          onClick={isRecording ? stopRecording : startRecording}
          className={`flex h-11 w-11 shrink-0 items-center justify-center rounded-full transition-colors ${
            isRecording
              ? 'bg-[#EF4444] text-white'
              : 'bg-[#E4E4E7] text-[#0A0A0A] hover:bg-white'
          }`}
          aria-label={isRecording ? 'Остановить запись' : 'Начать запись'}
        >
          {isTranscribing ? (
            <Loader2 className="h-5 w-5 animate-spin" />
          ) : isRecording ? (
            <Square className="h-4 w-4 fill-current" />
          ) : (
            <Mic className="h-5 w-5" />
          )}
        </button>
      </div>

      <textarea
        value={transcript}
        onChange={(e) => setTranscript(e.target.value)}
        rows={5}
        placeholder="Транскрипция появится здесь (можно отредактировать или ввести вручную)..."
        className="w-full rounded-xl border border-[#262626] bg-[#1C1C1E] p-3.5 text-sm text-white placeholder:text-[#71717A] focus:border-[#52525B] focus:outline-none leading-relaxed"
      />

      {errorMsg && (
        <div className="flex items-start gap-2 rounded-lg border border-[#EF4444]/30 bg-[#EF4444]/10 p-3 text-xs text-[#FCA5A5]">
          <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#EF4444]" />
          <span>{errorMsg}</span>
        </div>
      )}

      <button
        type="button"
        disabled={isEvaluating || transcript.trim().length < 3}
        onClick={handleEvaluate}
        className="flex w-full items-center justify-center gap-2 rounded-xl bg-[#E4E4E7] py-3.5 text-sm font-semibold text-[#0A0A0A] transition-colors hover:bg-white disabled:opacity-40"
      >
        {isEvaluating ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin" />
            Разбор речи...
          </>
        ) : (
          <>
            <Sparkles className="h-4 w-4" />
            Разобрать речь
          </>
        )}
      </button>

      {feedback && (
        <section className="rounded-xl border border-[#262626] bg-[#141414] p-4 space-y-4">
          <div className="flex items-center justify-between">
            <h3 className="text-sm font-semibold text-white">Обратная связь</h3>
            <span className="rounded-md border border-[#22C55E]/30 bg-[#22C55E]/10 px-2 py-0.5 font-mono text-xs font-semibold text-[#86EFAC]">
              {feedback.estimatedLevel}
            </span>
          </div>

          <p className="text-xs text-[#E4E4E7] leading-relaxed">{feedback.summary}</p>

          {feedback.fillerWords.length > 0 && (
            <div className="space-y-1.5">
              <div className="text-[11px] font-semibold uppercase tracking-wider text-[#A1A1AA]">
                Слова-паразиты / паузы
              </div>
              <div className="flex flex-wrap gap-1.5">
                {feedback.fillerWords.map((word) => (
                  <span
                    key={word}
                    className="rounded-md border border-[#F59E0B]/30 bg-[#F59E0B]/10 px-2 py-0.5 font-mono text-xs text-[#FCD34D]"
                  >
                    {word}
                  </span>
                ))}
              </div>
            </div>
          )}

          {feedback.grammarErrors.length > 0 && (
            <div className="space-y-1.5">
              <div className="flex items-center justify-between text-[11px] uppercase tracking-wider text-[#A1A1AA]">
                <span className="font-semibold">Ошибки</span>
                <span className="text-[#86EFAC]">В Errors</span>
              </div>
              {feedback.grammarErrors.map((err, idx) => (
                <div
                  key={`${err.wrong}-${idx}`}
                  className="space-y-1 rounded-lg border border-[#262626] bg-[#1C1C1E] p-2.5 text-xs"
                >
                  <div className="font-mono text-[#FCA5A5]">✗ {err.wrong}</div>
                  <div className="font-mono text-[#86EFAC]">✓ {err.right}</div>
                  <div className="text-[11px] text-[#A1A1AA]">{err.explanation}</div>
                </div>
              ))}
            </div>
          )}

          <div className="space-y-1.5 rounded-lg border border-[#22C55E]/25 bg-[#22C55E]/10 p-3">
            <div className="text-[11px] font-semibold uppercase tracking-wider text-[#86EFAC]">
              Более естественная версия
            </div>
            <p className="text-xs text-white leading-relaxed">{feedback.naturalVersion}</p>
          </div>
        </section>
      )}
    </div>
  );
}
