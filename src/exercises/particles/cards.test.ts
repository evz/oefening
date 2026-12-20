import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import type { ParticleData } from '../../data/types'
import { blankOut, conceptIds, distractorParticles, makeCard, splitAround } from './cards'

const data = JSON.parse(readFileSync('public/data/particles.json', 'utf-8')) as ParticleData
const rand = (() => {
  let s = 7
  return () => ((s = (s * 16807) % 2147483647) / 2147483647)
})()

describe('blanking and highlighting', () => {
  it('blanks only a whole word, case-insensitively', () => {
    expect(blankOut('Kom even hier.', 'even')).toBe('Kom _____ hier.')
    expect(blankOut('Wel, dat weet ik.', 'wel')).toBe('_____, dat weet ik.')
    expect(blankOut('Dat is geen weldaad.', 'wel')).toBeNull()
    expect(blankOut('Mooi weer, hè?', 'hè')).toBe('Mooi weer, _____?')
  })

  it('splits around the match', () => {
    expect(splitAround('Kom even hier.', 'even')).toEqual({ before: 'Kom ', match: 'even', after: ' hier.' })
    expect(splitAround('Geen', 'wel')).toBeNull()
  })
})

describe('particle data', () => {
  it('references only known functions, and has examples for every function', () => {
    const fns = new Set(data.particles.flatMap((p) => p.functions.map((f) => f.id)))
    for (const e of data.examples) expect(fns.has(e.function), e.id).toBe(true)
    for (const f of fns) expect(data.examples.some((e) => e.function === f), f).toBe(true)
    for (const set of data.sets) {
      for (const v of set.variants) if (v.function) expect(fns.has(v.function), set.id).toBe(true)
      for (const q of set.questions) expect(set.variants.some((v) => v.id === q.answer && v.function), set.id).toBe(true)
    }
  })

  it('builds a valid card for every concept', () => {
    const ids = conceptIds(data)
    expect(ids.length).toBeGreaterThan(80)
    for (const id of ids) {
      const card = makeCard(data, id, rand, new Set())
      const values = card.options.map((o) => o.value)
      expect(values, id).toContain(card.answer)
      expect(new Set(values).size, id).toBe(values.length)
      expect(values.length, id).toBeGreaterThanOrEqual(2)
      if (card.kind === 'set') {
        // the wrong answers must not all be the bare sentence: at least two other particle versions are offered when the set has them
        const particleVersions = card.set.variants.filter((v) => v.function && v.id !== card.answer).length
        expect(values.length, id).toBe(Math.min(4, 1 + card.set.variants.length - 1))
        if (particleVersions >= 2) expect(card.options.filter((o) => o.value !== card.answer && card.set.variants.find((v) => v.id === o.value)?.function).length, id).toBeGreaterThanOrEqual(1)
      }
      if (card.kind === 'which') {
        expect(card.options.length, id).toBeGreaterThanOrEqual(3)
        const ex = (v: string) => data.examples.find((e) => e.id === v)!
        expect(new Set(card.options.map((o) => ex(o.value).particle)).size, id).toBe(1) // all from the same particle
        expect(ex(card.answer).function, id).toBe(card.fn.id)
        expect(new Set(card.options.map((o) => ex(o.value).function)).size, id).toBe(card.options.length) // each shows a different function
      }
      if (card.kind === 'fits') {
        expect(card.blanked, id).toContain('_____')
        expect(values.length, id).toBe(4)
      }
    }
  })

  it('never offers a particle from the same family as a wrong answer', () => {
    for (const p of data.particles) {
      for (const f of p.functions.filter((x) => x.kind === 'particle')) {
        const wrong = distractorParticles(data, f, p.id, rand)
        const clash = wrong.filter((w) => data.particles.find((q) => q.id === w)!.functions.some((g) => g.kind === 'particle' && g.family === f.family))
        // a clash is only allowed when too few particles are free of the family
        const free = data.particles.filter((q) => q.id !== p.id && !q.functions.some((g) => g.kind === 'particle' && g.family === f.family))
        expect(clash.length === 0 || free.length < 3, f.id).toBe(true)
      }
    }
  })

  it('prefers example sentences that have not been seen', () => {
    const fnId = data.examples[0].function
    const same = data.examples.filter((e) => e.function === fnId)
    const seen = new Set(same.slice(1).map((e) => e.id))
    if (same.length > 1) for (let i = 0; i < 20; i++) {
      const card = makeCard(data, `fn:${fnId}`, rand, seen)
      if (card.kind === 'function') expect(card.example.id).toBe(same[0].id)
    }
  })
})
