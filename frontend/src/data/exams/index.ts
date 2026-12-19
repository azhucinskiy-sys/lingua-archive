import type { ExamDataset, Language } from '../../types';
import deExams from './de.json';
import enExams from './en.json';
import frExams from './fr.json';

export const EXAMS_BY_LANGUAGE: Record<Language, ExamDataset> = {
  EN: enExams as ExamDataset,
  DE: deExams as ExamDataset,
  FR: frExams as ExamDataset,
};
