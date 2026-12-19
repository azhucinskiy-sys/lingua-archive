import type { Language, ReadingPassage } from '../../types';
import bgReading from './bg.json';
import deReading from './de.json';
import enReading from './en.json';
import frReading from './fr.json';

export const READING_BY_LANGUAGE: Record<Language, ReadingPassage[]> = {
  EN: enReading as unknown as ReadingPassage[],
  DE: deReading as unknown as ReadingPassage[],
  FR: frReading as unknown as ReadingPassage[],
  BG: bgReading as unknown as ReadingPassage[],
};
