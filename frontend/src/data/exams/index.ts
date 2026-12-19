import type { ExamDataset, Language } from '../../types';
import bgExams from './bg.json';
import deExams from './de.json';
import enExams from './en.json';
import frExams from './fr.json';

export const EXAMS_BY_LANGUAGE: Record<Language, ExamDataset> = {
  EN: enExams as unknown as ExamDataset,
  DE: deExams as unknown as ExamDataset,
  FR: frExams as unknown as ExamDataset,
  BG: bgExams as unknown as ExamDataset,
};
