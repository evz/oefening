import type { Stat } from '../data/types'

export const RETIRE_AFTER = 5

export function shuffle<T>(items: T[], rand: () => number = Math.random): T[] {
  const out = [...items]
  for (let i = out.length - 1; i > 0; i--) {
    const j = Math.floor(rand() * (i + 1))
    ;[out[i], out[j]] = [out[j], out[i]]
  }
  return out
}

/**
 * Pick the ids for a session of up to `size` items:
 * 1. last answer wrong, most wrong first
 * 2. last answer right and fewer than RETIRE_AFTER correct, fewest correct first
 * 3. unseen, random
 * 4. retired, random
 * With no history at all this is simply a random sample.
 */
export function buildSession(
  ids: string[],
  stats: Record<string, Stat>,
  size: number,
  rand: () => number = Math.random,
  retireAfter: number = RETIRE_AFTER,
): string[] {
  const wrong: string[] = []
  const learning: string[] = []
  const unseen: string[] = []
  const retired: string[] = []

  for (const id of ids) {
    const s = stats[id]
    if (!s || s.lastResult === null) unseen.push(id)
    else if (s.lastResult === 'wrong') wrong.push(id)
    else if (s.correct < retireAfter) learning.push(id)
    else retired.push(id)
  }

  wrong.sort((a, b) => stats[b].wrong - stats[a].wrong)
  learning.sort((a, b) => stats[a].correct - stats[b].correct)

  return [...wrong, ...learning, ...shuffle(unseen, rand), ...shuffle(retired, rand)].slice(0, size)
}
