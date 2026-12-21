import type { ParticleData, ParticleExample, ParticleFunction, ParticleSet, SetQuestion } from '../../data/types'
import { buildSession, shuffle } from '../../session/buildSession'
import { masteryBar } from '../../session/mastery'
import { getStats } from '../../storage/progress'
import { getSeen, markSeen } from '../../storage/seen'

export interface Option {
  value: string
  label: string
  /** particle to mark inside the label (for sentence options) */
  highlight?: string
}

interface Base {
  concept: string
  fn: ParticleFunction
}
export interface FunctionCard extends Base {
  kind: 'function'
  example: ParticleExample
  options: Option[]
  answer: string
}
export interface FitsCard extends Base {
  kind: 'fits'
  example: ParticleExample
  blanked: string
  options: Option[]
  answer: string
}
export interface SetCard extends Base {
  kind: 'set'
  set: ParticleSet
  question: SetQuestion
  options: Option[]
  answer: string
}
export interface WhichCard extends Base {
  kind: 'which'
  particle: string
  example: ParticleExample
  options: Option[]
  answer: string
  /** what each option sentence shows, for the explanation */
  info: Record<string, { label: string; note: string }>
}
export type Card = FunctionCard | FitsCard | SetCard | WhichCard

const WORD = '[\\wèéëï]'
const wordRe = (particle: string) => new RegExp(`(?<!${WORD})${particle.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?!${WORD})`, 'i')

/** The sentence with the first whole-word occurrence of the particle replaced by a blank, or null. */
export function blankOut(sentence: string, particle: string): string | null {
  const re = wordRe(particle)
  return re.test(sentence) ? sentence.replace(re, '_____') : null
}

/** Split a sentence around the first whole-word occurrence of the particle (for highlighting). */
export function splitAround(sentence: string, particle: string): { before: string; match: string; after: string } | null {
  const m = wordRe(particle).exec(sentence)
  return m ? { before: sentence.slice(0, m.index), match: m[0], after: sentence.slice(m.index + m[0].length) } : null
}

function fnIndex(data: ParticleData) {
  const byId = new Map<string, ParticleFunction>()
  const particleOf = new Map<string, string>()
  for (const p of data.particles) {
    for (const f of p.functions) {
      byId.set(f.id, f)
      particleOf.set(f.id, p.id)
    }
  }
  return { byId, particleOf }
}

/** Particles that have no particle-function in the target's family: safe wrong answers for a "which fits?" card. */
export function distractorParticles(data: ParticleData, target: ParticleFunction, targetParticle: string, rand: () => number, n = 3): string[] {
  const overlap = (pid: string) =>
    data.particles.find((p) => p.id === pid)!.functions.filter((f) => f.kind === 'particle' && f.family === target.family).length
  const others = data.particles.filter((p) => p.id !== targetParticle).map((p) => p.id)
  const safe = others.filter((pid) => overlap(pid) === 0)
  const rest = others.filter((pid) => overlap(pid) > 0).sort((a, b) => overlap(a) - overlap(b))
  return [...shuffle(safe, rand), ...rest].slice(0, n)
}

export function conceptIds(data: ParticleData): string[] {
  const { byId, particleOf } = fnIndex(data)
  const ids: string[] = []
  for (const p of data.particles) {
    for (const f of p.functions) {
      const ex = data.examples.filter((e) => e.function === f.id)
      if (ex.length > 0 && p.functions.length >= 2) ids.push(`fn:${f.id}`)
      const blankable = ex.filter((e) => blankOut(e.sentence, e.particle))
      const others = p.functions.filter((g) => g.id !== f.id && data.examples.some((e) => e.function === g.id))
      if (ex.length > 0 && others.length >= 2) ids.push(`which:${f.id}`)
      if (f.kind === 'particle' && blankable.length > 0 && distractorParticles(data, f, p.id, () => 0.5).length >= 3) ids.push(`fit:${f.id}`)
    }
  }
  for (const set of data.sets) {
    set.questions.forEach((q, i) => {
      const fn = set.variants.find((v) => v.id === q.answer)?.function
      if (fn && byId.has(fn) && particleOf.has(fn)) ids.push(`set:${set.id}:${i}`)
    })
  }
  return ids
}

/** Human-checked examples are favoured: 40% of the time the pick is restricted to them (when the pool has any). */
const REVIEWED_SHARE = 0.4

function pick<T extends { id: string; reviewed?: boolean }>(pool: T[], seen: Set<string>, rand: () => number): T {
  const checked = pool.filter((x) => x.reviewed !== false)
  const base = checked.length > 0 && checked.length < pool.length && rand() < REVIEWED_SHARE ? checked : pool
  const fresh = base.filter((x) => !seen.has(x.id))
  const from = fresh.length > 0 ? fresh : base
  return from[Math.floor(rand() * from.length)]
}

export function makeCard(data: ParticleData, concept: string, rand: () => number, seen: Set<string>): Card {
  const { byId, particleOf } = fnIndex(data)
  const [kind, ...rest] = concept.split(':')

  if (kind === 'set') {
    const [setId, qi] = [rest.slice(0, -1).join(':'), Number(rest[rest.length - 1])]
    const set = data.sets.find((s) => s.id === setId)!
    const question = set.questions[qi]
    const right = set.variants.find((v) => v.id === question.answer)!
    // the answer plus up to three other versions: wrong answers are other particles (or none), not just "no particle"
    const wrong = shuffle(set.variants.filter((v) => v.id !== right.id), rand).slice(0, 3)
    const options = shuffle([right, ...wrong], rand).map((v) => ({ value: v.id, label: v.text }))
    return { kind: 'set', concept, fn: byId.get(right.function!)!, set, question, options, answer: right.id }
  }

  const fn = byId.get(rest.join(':'))!
  const particle = particleOf.get(fn.id)!
  const pool = data.examples.filter((e) => e.function === fn.id)

  if (kind === 'which') {
    // one sentence for this function, and one each for up to three other functions of the same particle, preferring other families
    const right = pick(pool, seen, rand)
    const cands = data.particles.find((p) => p.id === particle)!.functions.filter((g) => g.id !== fn.id && data.examples.some((e) => e.function === g.id))
    const chosen = [...shuffle(cands.filter((g) => g.family !== fn.family), rand), ...shuffle(cands.filter((g) => g.family === fn.family), rand)].slice(0, 3)
    const wrong = chosen.map((g) => pick(data.examples.filter((e) => e.function === g.id), seen, rand))
    const all = shuffle([right, ...wrong], rand)
    const info = Object.fromEntries(all.map((e) => [e.id, { label: byId.get(e.function)!.label, note: e.note }]))
    const options = all.map((e) => ({ value: e.id, label: e.sentence, highlight: e.particle }))
    return { kind: 'which', concept, fn, particle, example: right, options, answer: right.id, info }
  }

  if (kind === 'fit') {
    const example = pick(pool.filter((e) => blankOut(e.sentence, e.particle)), seen, rand)
    const wrong = distractorParticles(data, fn, particle, rand)
    const options = shuffle([particle, ...wrong], rand).map((p) => ({ value: p, label: p }))
    return { kind: 'fits', concept, fn, example, blanked: blankOut(example.sentence, example.particle)!, options, answer: particle }
  }

  const example = pick(pool, seen, rand)
  const siblings = data.particles.find((p) => p.id === particle)!.functions.filter((f) => f.id !== fn.id)
  const options = shuffle([fn, ...shuffle(siblings, rand).slice(0, 3)], rand).map((f) => ({ value: f.id, label: f.label }))
  return { kind: 'function', concept, fn, example, options, answer: fn.id }
}

export function makeSession(data: ParticleData, size: number, rand: () => number = Math.random): Card[] {
  const concepts = buildSession(conceptIds(data), getStats('particles'), size, rand, masteryBar('particles'))
  const seen = getSeen()
  return concepts.map((c) => {
    const card = makeCard(data, c, rand, seen)
    if (card.kind !== 'set') {
      seen.add(card.example.id)
      markSeen(card.example.id)
    }
    return card
  })
}
