import type { Language, ReadingPassage } from '../../types';
import deReading from './de.json';
import enReading from './en.json';
import frReading from './fr.json';

export const READING_BY_LANGUAGE: Record<Language, ReadingPassage[]> = {
  EN: enReading as unknown as ReadingPassage[],
  DE: deReading as unknown as ReadingPassage[],
  FR: frReading as unknown as ReadingPassage[],
};
