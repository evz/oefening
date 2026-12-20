import { matchesExact } from './answer'

/** Per-gap correctness; case and surrounding spaces are ignored, spelling is not. */
export function checkGaps(inputs: string[], answers: string[]): boolean[] {
  return answers.map((a, i) => matchesExact(inputs[i] ?? '', [a]))
}
