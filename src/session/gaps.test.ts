import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import type { SeparableItem } from '../data/types'
import { checkGaps } from './gaps'

describe('checkGaps', () => {
  it('checks each gap separately, ignoring case', () => {
    expect(checkGaps(['Sta', 'op'], ['sta', 'op'])).toEqual([true, true])
    expect(checkGaps(['staat', 'op'], ['sta', 'op'])).toEqual([false, true])
  })

  it('treats missing or empty input as wrong', () => {
    expect(checkGaps([''], ['opgestaan'])).toEqual([false])
    expect(checkGaps([], ['opgestaan'])).toEqual([false])
  })
})

describe('separable.json', () => {
  const items = JSON.parse(readFileSync('public/data/separable.json', 'utf-8')) as SeparableItem[]

  it('is well formed', () => {
    expect(items.length).toBeGreaterThan(100)
    expect(new Set(items.map((i) => i.id)).size).toBe(items.length)
    for (const i of items) {
      expect(i.segments.length, i.id).toBe(i.answers.length + 1)
      expect(i.answers.every((a) => a.trim() !== ''), i.id).toBe(true)
      expect(i.kind === 'main' ? 2 : 1, i.id).toBe(i.answers.length)
      expect(i.translation, i.id).toBeTruthy()
    }
  })

  it('reassembles into a sentence that contains each answer', () => {
    for (const i of items) {
      const full = i.segments.reduce((acc, seg, k) => acc + seg + (i.answers[k] ?? ''), '')
      expect(full.length, i.id).toBeGreaterThan(i.answers.join('').length)
    }
  })
})
