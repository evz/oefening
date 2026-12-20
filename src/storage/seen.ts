const KEY = 'oefening:particle-seen'
const CAP = 400

let cache: string[] | null = null

function load(): string[] {
  if (cache) return cache
  try {
    const raw = localStorage.getItem(KEY)
    cache = raw ? (JSON.parse(raw) as string[]) : []
  } catch {
    cache = []
  }
  return cache
}

/** Example sentences shown recently, so the particle exercise prefers fresh ones. */
export const getSeen = (): Set<string> => new Set(load())

export function markSeen(id: string) {
  const next = [...load().filter((x) => x !== id), id].slice(-CAP)
  cache = next
  try {
    localStorage.setItem(KEY, JSON.stringify(next))
  } catch {
    // keep the in-memory copy
  }
}

export function resetSeen() {
  cache = []
  try {
    localStorage.removeItem(KEY)
  } catch {
    // ignore
  }
}
