import type { Example, ExerciseKey, PhraseItem, VocabItem } from '../data/types'
import { dutchAnswers, glossKey, matchesEnglish, matchesExact, matchesPhrase } from '../session/answer'

export type Direction = 'nl2en' | 'en2nl'

export interface CardView {
  prompt: string
  note?: string
  /** what to show as the correct answer after a miss */
  display: string
  example?: Example
  check: (input: string) => boolean
}

export interface Deck {
  key: ExerciseKey
  title: string
  ids: string[]
  card: (id: string, dir: Direction) => CardView
}

const withArticle = (i: VocabItem) => (i.article ? `${i.article} ${i.nl}` : i.nl)

function groupByGloss<T extends { id: string }>(items: T[], glosses: (i: T) => string[]) {
  const map = new Map<string, T[]>()
  for (const item of items) {
    for (const g of glosses(item)) {
      const k = glossKey(g)
      map.set(k, [...(map.get(k) ?? []), item])
    }
  }
  return map
}

/** Words in the deck: all of them, or only the frequent ones (common === false marks course-only vocabulary). */
export const visibleVocab = (items: VocabItem[], onlyFrequent: boolean) => (onlyFrequent ? items.filter((i) => i.common !== false) : items)

export function vocabDeck(items: VocabItem[], onlyFrequent = false): Deck {
  const byId = new Map(items.map((i) => [i.id, i]))
  const byGloss = groupByGloss(items, (i) => i.en)
  return {
    key: 'vocab',
    title: 'Woordenschat',
    ids: visibleVocab(items, onlyFrequent).map((i) => i.id),
    card(id, dir) {
      const item = byId.get(id)!
      if (dir === 'nl2en') {
        return { prompt: withArticle(item), display: item.en.join(' / '), example: item.example, check: (s) => matchesEnglish(s, item.en) }
      }
      // any Dutch word that shares the prompted English gloss counts
      const same = byGloss.get(glossKey(item.en[0])) ?? [item]
      const accepted = same.flatMap((i) => dutchAnswers(i.nl, i.article))
      return { prompt: item.en[0], display: withArticle(item), example: item.example, check: (s) => matchesExact(s, accepted) }
    },
  }
}

export function phraseDeck(items: PhraseItem[]): Deck {
  const byId = new Map(items.map((i) => [i.id, i]))
  const byGloss = groupByGloss(items, (i) => [i.en[0]])
  return {
    key: 'phrases',
    title: 'Uitdrukkingen',
    ids: items.map((i) => i.id),
    card(id, dir) {
      const item = byId.get(id)!
      if (dir === 'nl2en') {
        return { prompt: item.nl, note: item.note, display: item.en[0], check: (s) => matchesPhrase(s, item.en) }
      }
      const same = byGloss.get(glossKey(item.en[0])) ?? [item]
      return { prompt: item.en[0], note: item.note, display: item.nl, check: (s) => matchesPhrase(s, same.map((i) => i.nl)) }
    },
  }
}
