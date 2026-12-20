const KEY = 'oefening:settings'

export type Language = 'nl' | 'en'

interface Settings {
  onlyFrequent: boolean
  language: Language
}

const defaults: Settings = { onlyFrequent: true, language: 'nl' }

function load(): Settings {
  try {
    const raw = localStorage.getItem(KEY)
    if (raw) return { ...defaults, ...(JSON.parse(raw) as Partial<Settings>) }
  } catch {
    // unavailable or corrupt: use defaults
  }
  return defaults
}

let cache: Settings | null = null
const listeners = new Set<() => void>()

function save(next: Settings) {
  cache = next
  try {
    localStorage.setItem(KEY, JSON.stringify(next))
  } catch {
    // keep the in-memory value
  }
}

export function getOnlyFrequent(): boolean {
  cache ??= load()
  return cache.onlyFrequent
}

export function setOnlyFrequent(value: boolean) {
  save({ ...(cache ?? load()), onlyFrequent: value })
}

export function getLanguage(): Language {
  cache ??= load()
  return cache.language
}

export function setLanguage(language: Language) {
  save({ ...(cache ?? load()), language })
  listeners.forEach((l) => l())
}

export function subscribeLanguage(listener: () => void) {
  listeners.add(listener)
  return () => listeners.delete(listener)
}
