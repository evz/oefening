const normalize = (s: string) => s.trim().replace(/\s+/g, ' ').toLowerCase()

/** Exact match after trimming, collapsing whitespace and ignoring case; accents and spelling must match. */
export function matchesExact(input: string, expected: string[]): boolean {
  const a = normalize(input)
  return a !== '' && expected.some((e) => normalize(e) === a)
}

/**
 * An expected answer with optional parts written in brackets, such as "to take (time)": the full text, the text without the
 * bracketed part, and the text with only the bracket characters removed all count.
 */
export function answerVariants(e: string): string[] {
  const without = e.replace(/\s*\([^)]*\)/g, '').replace(/\s+/g, ' ').trim()
  const bare = e.replace(/[()]/g, '').replace(/\s+/g, ' ').trim()
  return [...new Set([e, without, bare].filter((x) => x !== ''))]
}

const stripPunctuation = (s: string) => s.replace(/[’‘]/g, "'").replace(/[.,!?;:"“”¡¿]/g, '')

/** English answers: also accept without a leading "to ", "the " or "a ", without final punctuation, and without bracketed parts. */
export function matchesEnglish(input: string, expected: string[]): boolean {
  const strip = (s: string) => normalize(stripPunctuation(s)).replace(/^(to|the|a|an) /, '')
  const a = strip(input)
  return a !== '' && expected.flatMap(answerVariants).some((e) => strip(e) === a)
}

/** Phrases: like matchesExact, but punctuation is ignored and bracketed (optional) parts may be left out. */
export function matchesPhrase(input: string, expected: string[]): boolean {
  const strip = (s: string) => normalize(stripPunctuation(s)).replace(/\s+/g, ' ')
  const a = strip(input)
  return a !== '' && expected.flatMap(answerVariants).some((e) => strip(e) === a)
}

/** "zich concentreren (op)" -> ["zich concentreren (op)", "zich concentreren"] */
export function withOptionalParts(nl: string): string[] {
  const bare = nl.replace(/\s*\([^)]*\)/g, '').trim()
  return bare && bare !== nl ? [nl, bare] : [nl]
}

/** Dutch answers for nouns must include the article; "de/het" nouns accept either. */
export function dutchAnswers(nl: string, article?: string): string[] {
  const forms = withOptionalParts(nl)
  if (!article) return forms
  return article.split('/').flatMap((art) => forms.map((f) => `${art} ${f}`))
}

/** Key used to group items that share an English gloss ("to know" -> weten, kennen). */
export const glossKey = (en: string) => normalize(en).replace(/^(to|the|a|an) /, '')

const HEBBEN = ['heb', 'hebt', 'heeft', 'heeft', 'hebben', 'hebben', 'hebben']
const ZIJN = ['ben', 'bent', 'bent', 'is', 'zijn', 'zijn', 'zijn']

/** Perfect-tense cell answers for person index i (0..6): every allowed auxiliary + participle. */
export function perfectAnswers(aux: ('hebben' | 'zijn')[], participle: string, i: number): string[] {
  return aux.map((a) => `${a === 'hebben' ? HEBBEN[i] : ZIJN[i]} ${participle}`)
}
