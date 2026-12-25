/** Credits for sentences taken from NPO subtitles. src looks like "npo:<MID>:<cue>" (see scripts/npo/). */
export interface EpisodeSource {
  show: string
  season: number
  episode: number | null
  title: string | null
  broadcaster: string
}

/** public/data/sources.json: only the episodes behind sentences that are actually shipped. */
export type Sources = Record<string, EpisodeSource>

export const isNpo = (src: string | undefined): src is string => !!src && src.startsWith('npo:')

/** "Flikken Maastricht · S14E1 “Titel” · AVROTROS / NPO", or null when the source is unknown. */
export function creditFor(src: string, sources: Sources | null): string | null {
  if (!isNpo(src) || !sources) return null
  const ep = sources[src.split(':')[1]]
  if (!ep) return null
  const code = `S${ep.season}${ep.episode ? `E${ep.episode}` : ''}`
  return [ep.show, code, ep.title ? `“${ep.title}”` : null, ep.broadcaster].filter(Boolean).join(' · ')
}
