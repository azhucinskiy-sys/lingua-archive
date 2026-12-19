import type { Language, SpeakingCard, WritingTask } from '../../types';

export const WRITING_TASKS_BY_LANGUAGE: Record<Language, WritingTask[]> = {
  EN: [
    {
      id: 'en-w-ielts-2',
      language: 'EN',
      exam: 'IELTS Task 2',
      title: 'Remote Work Essay',
      level: 'B2',
      prompt:
        'Some people believe remote work improves productivity and quality of life, while others argue it weakens teamwork. Discuss both views and give your opinion.',
      minWords: 120,
      durationMinutes: 20,
    },
    {
      id: 'en-w-ielts-1',
      language: 'EN',
      exam: 'IELTS Task 1',
      title: 'Trend Summary',
      level: 'B2',
      prompt:
        'Summarize the shift between public transport and private cars in a mid-sized city between 2015 and 2025, assuming car usage fell steadily while cycling doubled.',
      minWords: 100,
      durationMinutes: 15,
    },
  ],
  DE: [
    {
      id: 'de-w-goethe-b1',
      language: 'DE',
      exam: 'Goethe B1 Brief',
      title: 'Entschuldigung & Vorschlag',
      level: 'B1',
      prompt:
        'Sie können nicht zum geplanten Treffen mit einem Freund kommen. Erklären Sie den Grund, entschuldigen Sie sich und schlagen Sie einen neuen Termin vor.',
      minWords: 80,
      durationMinutes: 15,
    },
    {
      id: 'de-w-goethe-b2',
      language: 'DE',
      exam: 'Goethe B2 Stellungnahme',
      title: 'Smartphones im Unterricht',
      level: 'B2',
      prompt:
        'Äußern Sie Ihre Meinung zur Nutzung von Smartphones in Sprachkursen. Nennen Sie Vorteile, mögliche Nachteile und eine Alternative.',
      minWords: 120,
      durationMinutes: 20,
    },
  ],
  FR: [
    {
      id: 'fr-w-delf-b1',
      language: 'FR',
      exam: 'DELF B1 Lettre',
      title: 'Message professionnel',
      level: 'B1',
      prompt:
        'Écrivez un e-mail à votre responsable pour demander un jour de télétravail par semaine en expliquant les avantages pour l’équipe.',
      minWords: 100,
      durationMinutes: 15,
    },
    {
      id: 'fr-w-delf-b2',
      language: 'FR',
      exam: 'DELF B2 Essai',
      title: 'Ville piétonne',
      level: 'B2',
      prompt:
        'Pensez-vous qu’il faille interdire les voitures dans le centre-ville ? Présentez des arguments nuancés et concluez par votre point de vue.',
      minWords: 130,
      durationMinutes: 20,
    },
  ],
  BG: [
    {
      id: 'bg-w-b1-letter',
      language: 'BG',
      exam: 'Изпит B1 Писмо',
      title: 'Среща с приятел',
      level: 'B1',
      prompt:
        'Напишете кратко писмо до приятел: обяснете защо не можете да дойдете на срещата в събота, извинете се и предложете нов ден и място.',
      minWords: 80,
      durationMinutes: 15,
    },
    {
      id: 'bg-w-b2-essay',
      language: 'BG',
      exam: 'Изпит B2 Есе',
      title: 'Дистанционната работа',
      level: 'B2',
      prompt:
        'Какви са предимствата и недостатъците на работата от вкъщи? Представете две гледни точки и изразете личното си мнение.',
      minWords: 120,
      durationMinutes: 20,
    },
  ],
};

export const SPEAKING_CARDS_BY_LANGUAGE: Record<Language, SpeakingCard[]> = {
  EN: [
    {
      id: 'en-s-1',
      language: 'EN',
      exam: 'IELTS Part 2',
      level: 'B2',
      question: 'Describe a skill you learned recently that helps you in daily life.',
      bullets: ['What the skill is', 'How you practiced it', 'Why it matters to you now'],
      prepSeconds: 60,
    },
    {
      id: 'en-s-2',
      language: 'EN',
      exam: 'Cambridge C1',
      level: 'C1',
      question: 'To what extent should cities prioritize cycling over private cars?',
      bullets: ['Short-term challenges', 'Environmental impact', 'Long-term benefits'],
      prepSeconds: 45,
    },
  ],
  DE: [
    {
      id: 'de-s-1',
      language: 'DE',
      exam: 'Goethe B1 Teil 2',
      level: 'B1',
      question: 'Sprechen Sie über Ihre Erfahrungen mit dem Sprachenlernen über Apps.',
      bullets: ['Eigene Erfahrung', 'Vor- und Nachteile', 'Ihr Fazit'],
      prepSeconds: 60,
    },
    {
      id: 'de-s-2',
      language: 'DE',
      exam: 'Goethe B2',
      level: 'B2',
      question: 'Wie verändert Homeoffice den Alltag junger Berufstätiger?',
      bullets: ['Flexibilität', 'Soziale Kontakte', 'Klare Grenzen'],
      prepSeconds: 60,
    },
  ],
  FR: [
    {
      id: 'fr-s-1',
      language: 'FR',
      exam: 'DELF B1',
      level: 'B1',
      question: 'Racontez un voyage ou un déplacement qui vous a particulièrement marqué.',
      bullets: ['Où et quand', 'Ce qui s’est passé', 'Ce que vous avez retenu'],
      prepSeconds: 60,
    },
    {
      id: 'fr-s-2',
      language: 'FR',
      exam: 'DELF B2',
      level: 'B2',
      question: 'Les réseaux sociaux facilitent-ils vraiment la communication ?',
      bullets: ['Avantages pratiques', 'Limites et superficialité', 'Votre opinion'],
      prepSeconds: 60,
    },
  ],
  BG: [
    {
      id: 'bg-s-1',
      language: 'BG',
      exam: 'Изпит B1 Говорене',
      level: 'B1',
      question: 'Разкажете за любим град или пътуване в България.',
      bullets: ['Къде и кога бяхте', 'Какво видяхте', 'Защо ви хареса'],
      prepSeconds: 60,
    },
    {
      id: 'bg-s-2',
      language: 'BG',
      exam: 'Изпит B2 Говорене',
      level: 'B2',
      question: 'Помагат ли мобилните приложения за по-бързо учене на чужд език?',
      bullets: ['Личен опит', 'Предимства и ограничения', 'Вашето заключение'],
      prepSeconds: 60,
    },
  ],
};
