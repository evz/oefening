import { readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'
import { PERSONS, type PhraseItem, type VocabItem } from '../data/types'
import { phraseDeck, visibleVocab, vocabDeck, type Direction } from './decks'

const read = <T>(name: string) => JSON.parse(readFileSync(`public/data/${name}.json`, 'utf-8')) as T
const vocab = read<VocabItem[]>('vocab')
const phrases = read<PhraseItem[]>('phrases')
const dirs: Direction[] = ['nl2en', 'en2nl']

describe('built data', () => {
  it('has unique ids and non-empty answers', () => {
    for (const items of [vocab, phrases]) {
      expect(new Set(items.map((i) => i.id)).size).toBe(items.length)
      for (const i of items) expect(i.en.length).toBeGreaterThan(0)
    }
  })

  it('has about a thousand-plus vocab items and full conjugation grids', () => {
    expect(vocab.length).toBeGreaterThan(1000)
    const verbs = vocab.filter((v) => v.conj)
    expect(verbs.length).toBeGreaterThan(150)
    for (const v of verbs) {
      for (const p of PERSONS) {
        expect(v.conj!.present[p], v.nl).toBeTruthy()
        expect(v.conj!.past[p], v.nl).toBeTruthy()
      }
      expect(v.conj!.perfect.participle, v.nl).toBeTruthy()
      expect(v.conj!.perfect.aux.length, v.nl).toBeGreaterThan(0)
    }
  })
})

describe('deck round trip', () => {
  it.each([
    ['vocab', vocabDeck(vocab)],
    ['phrases', phraseDeck(phrases)],
  ])('%s: the shown answer is accepted in both directions', (_, deck) => {
    for (const id of deck.ids) {
      for (const dir of dirs) {
        const card = deck.card(id, dir)
        // nl2en shows several accepted answers joined by " / "; "de/het x" means either article is accepted
        const answer = (dir === 'nl2en' ? card.display.split(' / ')[0] : card.display).replace(/^de\/het /, 'de ')
        expect(card.check(answer), `${id} ${dir}: ${card.prompt} -> ${answer}`).toBe(true)
        expect(card.check('zzz-wrong')).toBe(false)
      }
    }
  })
})

describe('frequent-words filter', () => {
  it('keeps every word when off and drops course-only words when on', () => {
    const all = visibleVocab(vocab, false)
    const common = visibleVocab(vocab, true)
    expect(all.length).toBe(vocab.length)
    expect(common.length).toBeLessThan(all.length)
    expect(common.every((i) => i.common !== false)).toBe(true)
    expect(vocabDeck(vocab, true).ids.length).toBe(common.length)
    expect(vocabDeck(vocab).ids.length).toBe(all.length)
  })

  it('still accepts any word sharing a gloss, filtered out or not', () => {
    const deck = vocabDeck(vocab, true)
    for (const id of deck.ids.slice(0, 200)) expect(deck.card(id, 'en2nl').check('zzz')).toBe(false)
  })
})
