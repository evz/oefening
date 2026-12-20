export type Tense = 'present' | 'past' | 'perfect'

export const PERSONS = ['ik', 'jij', 'u', 'hij/zij/het', 'wij', 'jullie', 'zij'] as const
export type Person = (typeof PERSONS)[number]

export interface Example {
  nl: string
  en: string
  src?: string
}

export interface Conjugation {
  present: Record<Person, string>
  past: Record<Person, string>
  perfect: { aux: ('hebben' | 'zijn')[]; participle: string }
}

export interface VocabItem {
  id: string
  nl: string
  article?: 'de' | 'het' | 'de/het'
  pos: string
  en: string[]
  /** among the most frequent words (not just course vocabulary) */
  common?: boolean
  example?: Example
  conj?: Conjugation
}

export interface PhraseItem {
  id: string
  nl: string
  en: string[]
  category?: string
  note?: string
  example?: Example
}

export type GapKind = 'main' | 'perfect' | 'attached'

/** A sentence with one or two blanks: segments.length === answers.length + 1. */
export interface SeparableItem {
  id: string
  verbId: string
  verb: string
  en: string
  kind: GapKind
  segments: string[]
  answers: string[]
  hint?: string
  translation: string
  src: string
}

export interface ParticleFunction {
  id: string
  label: string
  kind: 'particle' | 'adverb' | 'not_particle'
  description: string
  cues: string
  english: string
  family: string
}

export interface ParticleInfo {
  id: string
  summary: string
  functions: ParticleFunction[]
}

export interface ParticleExample {
  id: string
  particle: string
  function: string
  sentence: string
  translation: string | null
  note: string
  src: string
  /** false for examples labeled automatically and not checked by a person */
  reviewed?: boolean
}

export interface SetVariant {
  id: string
  text: string
  gloss: string
  function?: string
}

export interface SetQuestion {
  q: string
  /** id of the variant that carries the nuance */
  answer: string
  explanation: string
}

/** One sentence frame in several versions (none / different particles). */
export interface ParticleSet {
  id: string
  variants: SetVariant[]
  questions: SetQuestion[]
}

export interface ParticleData {
  particles: ParticleInfo[]
  examples: ParticleExample[]
  sets: ParticleSet[]
}

export interface Stat {
  correct: number
  wrong: number
  lastResult: 'correct' | 'wrong' | null
  lastSeen: number
}

export type ExerciseKey = 'vocab' | 'phrases' | 'conjPresent' | 'conjPast' | 'conjPerfect' | 'separable' | 'particles'

export interface Progress {
  version: 1
  exercises: Record<ExerciseKey, Record<string, Stat>>
}
