import { readdirSync, readFileSync, statSync } from 'node:fs'
import { join } from 'node:path'
import { describe, expect, it } from 'vitest'
import { EN } from './en'
import { translate } from './index'

function files(dir: string): string[] {
  return readdirSync(dir).flatMap((f) => {
    const p = join(dir, f)
    if (statSync(p).isDirectory()) return files(p)
    return /\.(tsx?)$/.test(f) && !/\.test\./.test(f) && !p.includes('/i18n/') ? [p] : []
  })
}

const unescape = (s: string) => s.replace(/\\'/g, "'")

/** Every Dutch source string the UI can show: t('…') calls plus the constant tables that are passed through t() later. */
function sourceKeys(): Map<string, string> {
  const keys = new Map<string, string>()
  const add = (k: string, file: string) => keys.set(unescape(k), file)
  for (const f of files('src')) {
    const src = readFileSync(f, 'utf-8')
    for (const m of src.matchAll(/\bt\('((?:[^'\\]|\\.)*)'/g)) add(m[1], f)
    for (const m of src.matchAll(/\b(?:title|blurb|unit)="([^"]+)"/g)) add(m[1], f)
    for (const m of src.matchAll(/\blabel: '((?:[^'\\]|\\.)*)'/g)) if (f.endsWith('Settings.tsx')) add(m[1], f)
    for (const m of src.matchAll(/\btitle: '((?:[^'\\]|\\.)*)'/g)) if (f.endsWith('decks.ts')) add(m[1], f)
    // constant tables: either on one line, or a block closed by a line starting with }
    const tables = [
      ...src.matchAll(/const (?:TITLES|KIND_LABELS|QUESTION|KIND)\b[^=\n]*= \{([^\n}]*)\}/g),
      ...src.matchAll(/const (?:TITLES|KIND_LABELS|QUESTION|KIND)\b[^=\n]*= \{\n([\s\S]*?)\n\}/g),
    ]
    for (const table of tables) {
      for (const v of table[1].matchAll(/:\s*'((?:[^'\\]|\\.)*)'/g)) add(v[1], f)
    }
  }
  return keys
}

describe('translations', () => {
  it('has an English entry for every Dutch UI string', () => {
    const missing = [...sourceKeys()].filter(([k]) => !(k in EN)).map(([k, f]) => `${f}: ${k}`)
    expect(missing).toEqual([])
  })

  it('has no unused entries that are misspelled copies of keys (every English key is used somewhere)', () => {
    const used = new Set(sourceKeys().keys())
    // hints coming from the data files are translated dynamically; allow them
    const dynamic = new Set(['infinitief', 'voltooid deelwoord', 'o.t.t.', 'o.v.t.', 'Engelse Wiktionary'])
    const unused = Object.keys(EN).filter((k) => !used.has(k) && !dynamic.has(k))
    expect(unused).toEqual([])
  })

  it('keeps the {placeholders} identical in both languages', () => {
    for (const [nl, en] of Object.entries(EN)) {
      const ph = (s: string) => (s.match(/\{\w+\}/g) ?? []).sort().join(',')
      expect(ph(en), nl).toBe(ph(nl))
    }
  })

  it('translates and substitutes', () => {
    expect(translate('en', 'Controleer')).toBe('Check')
    expect(translate('nl', 'Controleer')).toBe('Controleer')
    expect(translate('en', '{score} / {total} goed', { score: 3, total: 10 })).toBe('3 / 10 correct')
    expect(translate('en', 'iets zonder vertaling')).toBe('iets zonder vertaling')
  })
})
