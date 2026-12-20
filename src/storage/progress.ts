import type { ExerciseKey, Progress, Stat } from '../data/types'

const KEY = 'oefening:v1'
const EXERCISES: ExerciseKey[] = ['vocab', 'phrases', 'conjPresent', 'conjPast', 'conjPerfect', 'separable', 'particles']

const empty = (): Progress => ({
  version: 1,
  exercises: { vocab: {}, phrases: {}, conjPresent: {}, conjPast: {}, conjPerfect: {}, separable: {}, particles: {} },
})

// In-memory copy so the app keeps working when localStorage is unavailable.
let cache: Progress | null = null

export function loadProgress(): Progress {
  if (cache) return cache
  let loaded = empty()
  try {
    const raw = localStorage.getItem(KEY)
    if (raw) {
      const parsed = JSON.parse(raw) as Progress
      if (parsed.version === 1) {
        loaded = { ...loaded, exercises: { ...loaded.exercises, ...parsed.exercises } }
      }
    }
  } catch {
    // unavailable or corrupt: start empty
  }
  cache = loaded
  return cache
}

function save(p: Progress) {
  cache = p
  try {
    localStorage.setItem(KEY, JSON.stringify(p))
  } catch {
    // keep the in-memory copy
  }
}

export function getStats(ex: ExerciseKey): Record<string, Stat> {
  return loadProgress().exercises[ex]
}

export function recordResult(ex: ExerciseKey, id: string, correct: boolean) {
  const p = loadProgress()
  const prev = p.exercises[ex][id] ?? { correct: 0, wrong: 0, lastResult: null, lastSeen: 0 }
  p.exercises[ex][id] = {
    correct: prev.correct + (correct ? 1 : 0),
    wrong: prev.wrong + (correct ? 0 : 1),
    lastResult: correct ? 'correct' : 'wrong',
    lastSeen: Date.now(),
  }
  save(p)
}

export function resetExercise(ex: ExerciseKey) {
  const p = loadProgress()
  p.exercises[ex] = {}
  save(p)
}

export function resetAll() {
  save(empty())
}

export function exportProgress(): string {
  return JSON.stringify(loadProgress(), null, 2)
}

export function importProgress(json: string) {
  const parsed = JSON.parse(json) as Progress
  if (parsed.version !== 1 || typeof parsed.exercises !== 'object') throw new Error('Not an oefening progress file')
  const p = empty()
  for (const ex of EXERCISES) p.exercises[ex] = parsed.exercises[ex] ?? {}
  save(p)
}

/** Verbs unlock for conjugation once they have been answered correctly in the vocab drill. */
export function unlockedVerbIds(): string[] {
  return Object.entries(getStats('vocab'))
    .filter(([, s]) => s.correct >= 1)
    .map(([id]) => id)
}

/** Test hook: drop the in-memory cache. */
export function _clearCache() {
  cache = null
}
