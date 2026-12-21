import { describe, expect, it } from 'vitest'
import type { Stat } from '../data/types'
import { buildSession } from './buildSession'

const stat = (correct: number, wrong: number, lastResult: Stat['lastResult']): Stat => ({
  correct,
  wrong,
  lastResult,
  lastSeen: 1,
})

const ids = (n: number) => Array.from({ length: n }, (_, i) => `w${i}`)

describe('buildSession', () => {
  it('returns a random sample of the requested size with no history', () => {
    const out = buildSession(ids(100), {}, 50)
    expect(out).toHaveLength(50)
    expect(new Set(out).size).toBe(50)
  })

  it('orders wrong, then learning, then unseen, then retired', () => {
    const stats = {
      w0: stat(1, 1, 'wrong'),
      w1: stat(0, 3, 'wrong'),
      w2: stat(4, 0, 'correct'),
      w3: stat(2, 0, 'correct'),
      w4: stat(5, 0, 'correct'),
    }
    const out = buildSession(ids(6), stats, 10, () => 0.5)
    expect(out.slice(0, 4)).toEqual(['w1', 'w0', 'w3', 'w2'])
    expect(out[4]).toBe('w5') // unseen
    expect(out[5]).toBe('w4') // retired comes last
  })

  it('stops showing retired words while other words fill the session', () => {
    const stats = { w0: stat(5, 0, 'correct') }
    const out = buildSession(ids(3), stats, 2)
    expect(out).not.toContain('w0')
  })

  it('retires items at a custom threshold', () => {
    const stats = { w0: stat(3, 0, 'correct') }
    expect(buildSession(ids(3), stats, 2, () => 0.5, 3)).not.toContain('w0') // retired at 3
    expect(buildSession(ids(3), stats, 3, () => 0.5)).toContain('w0') // still learning at the default of 5
  })

  it('truncates to the session size', () => {
    const stats = Object.fromEntries(ids(10).map((id) => [id, stat(0, 1, 'wrong')]))
    expect(buildSession(ids(10), stats, 4)).toHaveLength(4)
  })
})
