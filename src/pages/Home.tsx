import { Link } from 'react-router-dom'
import { useParticles, usePhrases, useSeparable, useVocab } from '../data/load'
import type { ExerciseKey } from '../data/types'
import { visibleVocab } from '../exercises/decks'
import { conceptIds } from '../exercises/particles/cards'
import { useT } from '../i18n'
import { masteryBar } from '../session/mastery'
import { getStats, unlockedVerbIds } from '../storage/progress'
import { getOnlyFrequent } from '../storage/settings'

function summary(key: ExerciseKey, ids: string[]) {
  const stats = getStats(key)
  const bar = masteryBar(key)
  let seen = 0
  let mastered = 0
  let toReview = 0
  for (const id of ids) {
    const s = stats[id]
    if (!s) continue
    seen++
    if (s.correct >= bar) mastered++
    if (s.lastResult === 'wrong') toReview++
  }
  return { total: ids.length, seen, mastered, toReview }
}

interface TileProps {
  to: string
  title: string
  blurb: string
  /** what the numbers count, in Dutch (translated): woorden, zinnen, werkwoorden, ... */
  unit: string
  ids: string[]
  k: ExerciseKey
  locked?: boolean
  /** extra line, already translated (for example how many verbs are unlocked) */
  extra?: string
}

function Tile({ to, title, blurb, unit, ids, k, locked, extra }: TileProps) {
  const t = useT()
  const s = summary(k, ids)
  return (
    <Link to={to} className="tile">
      <h2>{t(title)}</h2>
      <p className="muted">{t(blurb)}</p>
      {locked ? (
        <p className="stats">{t('Beantwoord werkwoorden goed bij Woordenschat om dit te ontgrendelen')}</p>
      ) : (
        <>
          {extra && <p className="stats">{extra}</p>}
          <p className="stats">
            {t('{seen}/{total} {unit} geoefend · {mastered} beheerst · {review} te herhalen', {
              seen: s.seen,
              total: s.total,
              unit: t(unit),
              mastered: s.mastered,
              review: s.toReview,
            })}
          </p>
        </>
      )}
    </Link>
  )
}

export function Home() {
  const t = useT()
  const vocab = useVocab()
  const phrases = usePhrases()
  const separable = useSeparable()
  const particles = useParticles()
  const error = vocab.error ?? phrases.error ?? separable.error ?? particles.error
  if (error) return <p className="bad">{error}</p>
  if (!vocab.data || !phrases.data || !separable.data || !particles.data) return <p className="muted">{t('Laden…')}</p>

  const unlocked = new Set(unlockedVerbIds())
  const verbIds = vocab.data.filter((i) => i.conj && unlocked.has(i.id)).map((i) => i.id)
  const locked = verbIds.length === 0
  const unlockedLine = t('{total} van {all} werkwoorden ontgrendeld', { total: verbIds.length, all: vocab.data.filter((i) => i.conj).length })

  return (
    <div className="tiles">
      <Tile to="/vocab" title="Woordenschat" blurb="Woorden, met de/het. Nederlands ⇄ Engels." unit="woorden" ids={visibleVocab(vocab.data, getOnlyFrequent()).map((i) => i.id)} k="vocab" />
      <Tile to="/conj/present" title="Vervoeging: tegenwoordige tijd" blurb="O.t.t. van werkwoorden die je kent." unit="werkwoorden" ids={verbIds} k="conjPresent" locked={locked} extra={unlockedLine} />
      <Tile to="/conj/past" title="Vervoeging: verleden tijd" blurb="O.v.t. van werkwoorden die je kent." unit="werkwoorden" ids={verbIds} k="conjPast" locked={locked} extra={unlockedLine} />
      <Tile to="/conj/perfect" title="Vervoeging: voltooide tijd" blurb="V.t.t. met hebben / zijn." unit="werkwoorden" ids={verbIds} k="conjPerfect" locked={locked} extra={unlockedLine} />
      <Tile to="/separable" title="Scheidbare werkwoorden" blurb="Vul de ontbrekende delen in: ik sta … op." unit="zinnen" ids={separable.data.map((i) => i.id)} k="separable" />
      <Tile to="/particles" title="Modale partikels" blurb="Wat voegen even, toch, wel en nou toe aan een zin?" unit="onderdelen" ids={conceptIds(particles.data)} k="particles" />
      <Tile to="/phrases" title="Uitdrukkingen" blurb="Handige alledaagse uitdrukkingen." unit="uitdrukkingen" ids={phrases.data.map((i) => i.id)} k="phrases" />
    </div>
  )
}
