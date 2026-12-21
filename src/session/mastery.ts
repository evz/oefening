import type { ExerciseKey } from '../data/types'

/** Correct answers after which an item counts as mastered (and drops behind unseen items in a session). */
export const DEFAULT_MASTERY = 5

/**
 * Modal-particle skills need fewer repeats: every correct answer comes on a different sentence, so three right answers are
 * three independent pieces of evidence, not three repeats of the same item.
 */
const MASTERY: Partial<Record<ExerciseKey, number>> = { particles: 3 }

export const masteryBar = (key: ExerciseKey): number => MASTERY[key] ?? DEFAULT_MASTERY
