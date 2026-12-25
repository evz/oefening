import { useEffect, useState } from 'react'
import type { Sources } from './credit'
import type { ParticleData, PhraseItem, SeparableItem, VocabItem } from './types'

const cache = new Map<string, Promise<unknown>>()

function load<T>(name: string): Promise<T> {
  let p = cache.get(name)
  if (!p) {
    p = fetch(`${import.meta.env.BASE_URL}data/${name}.json`).then((r) => {
      if (!r.ok) throw new Error(`Kon ${name}.json niet laden (${r.status})`)
      return r.json()
    })
    cache.set(name, p)
  }
  return p as Promise<T>
}

function useData<T>(name: string): { data: T | null; error: string | null } {
  const [state, setState] = useState<{ data: T | null; error: string | null }>({ data: null, error: null })
  useEffect(() => {
    let live = true
    load<T>(name).then(
      (data) => live && setState({ data, error: null }),
      (e: Error) => live && setState({ data: null, error: e.message }),
    )
    return () => {
      live = false
    }
  }, [name])
  return state
}

export const useVocab = () => useData<VocabItem[]>('vocab')
export const usePhrases = () => useData<PhraseItem[]>('phrases')
export const useSeparable = () => useData<SeparableItem[]>('separable')
export const useParticles = () => useData<ParticleData>('particles')
export const useSources = () => useData<Sources>('sources')
