import { useSyncExternalStore } from 'react'
import { getLanguage, subscribeLanguage, type Language } from '../storage/settings'
import { EN } from './en'

/** The Dutch source text is the key. In English mode a missing entry falls back to Dutch (a test lists any missing). */
export function translate(lang: Language, nl: string, vars?: Record<string, string | number>): string {
  let s = lang === 'en' ? (EN[nl] ?? nl) : nl
  if (vars) for (const [k, v] of Object.entries(vars)) s = s.replaceAll(`{${k}}`, String(v))
  return s
}

export function useT() {
  const lang = useSyncExternalStore(subscribeLanguage, getLanguage)
  return (nl: string, vars?: Record<string, string | number>) => translate(lang, nl, vars)
}

export function useLanguage(): Language {
  return useSyncExternalStore(subscribeLanguage, getLanguage)
}
