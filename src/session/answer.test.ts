import { describe, expect, it } from 'vitest'
import { dutchAnswers, matchesEnglish, matchesExact, matchesPhrase, perfectAnswers } from './answer'

describe('answer matching', () => {
  it('requires the article for nouns', () => {
    const exp = dutchAnswers('huis', 'het')
    expect(matchesExact('het huis', exp)).toBe(true)
    expect(matchesExact('huis', exp)).toBe(false)
    expect(matchesExact('de huis', exp)).toBe(false)
  })

  it('accepts either article for de/het nouns', () => {
    const exp = dutchAnswers('bak', 'de/het')
    expect(matchesExact('de bak', exp)).toBe(true)
    expect(matchesExact('het bak', exp)).toBe(true)
  })

  it('ignores case and extra spacing but not accents', () => {
    expect(matchesExact('  Het   HUIS ', ['het huis'])).toBe(true)
    expect(matchesExact('cafe', ['café'])).toBe(false)
  })

  it('treats a leading "to"/"the" as optional for English', () => {
    expect(matchesEnglish('offer', ['to offer'])).toBe(true)
    expect(matchesEnglish('to offer', ['offer'])).toBe(true)
    expect(matchesEnglish('house', ['the house'])).toBe(true)
  })

  it('ignores punctuation for phrases', () => {
    expect(matchesPhrase('hoe gaat het', ['Hoe gaat het?'])).toBe(true)
    expect(matchesPhrase("i'm sorry", ['I’m sorry.'])).toBe(true)
    expect(matchesPhrase('hoe gaat', ['Hoe gaat het?'])).toBe(false)
  })

  it('accepts optional parenthesised parts', () => {
    const exp = dutchAnswers('zich concentreren (op)')
    expect(matchesExact('zich concentreren', exp)).toBe(true)
    expect(matchesExact('zich concentreren (op)', exp)).toBe(true)
  })

  it('builds perfect answers for both auxiliaries', () => {
    expect(perfectAnswers(['hebben', 'zijn'], 'gezwommen', 3)).toEqual(['heeft gezwommen', 'is gezwommen'])
  })

  it('ignores final punctuation and bracketed parts in English answers', () => {
    expect(matchesEnglish('congratulations', ['congratulations!'])).toBe(true)
    expect(matchesEnglish('right', ['right?'])).toBe(true)
    expect(matchesEnglish('to take', ['to take (time)'])).toBe(true)
    expect(matchesEnglish('take time', ['to take (time)'])).toBe(true)
    expect(matchesEnglish('to take (time)', ['to take (time)'])).toBe(true)
    expect(matchesEnglish('to think', ['to think (about)'])).toBe(true)
  })

  it('accepts phrases with the optional bracketed part left out or the brackets dropped', () => {
    expect(matchesPhrase('er is brand', ['(Er is) brand!'])).toBe(true)
    expect(matchesPhrase('brand', ['(Er is) brand!'])).toBe(true)
    expect(matchesPhrase('dank je', ['dank je (wel)'])).toBe(true)
    expect(matchesPhrase('dank je wel', ['dank je (wel)'])).toBe(true)
    expect(matchesPhrase('dank', ['dank je (wel)'])).toBe(false)
  })

  it('rejects empty input', () => {
    expect(matchesExact('   ', ['x'])).toBe(false)
  })
})
