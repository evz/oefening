import { Link } from 'react-router-dom'
import { useParticles, usePhrases, useSeparable, useVocab } from '../data/load'
import type { ExerciseKey } from '../data/types'
import { visibleVocab } from '../exercises/decks'
import { conceptIds } from '../exercises/particles/cards'
import { useT } from '../i18n'
import { RETIRE_AFTER } from '../session/buildSession'
import { getStats, unlockedVerbIds } from '../storage/progress'
import { getOnlyFrequent } from '../storage/settings'

function summary(key: ExerciseKey, ids: string[]) {
  const stats = getStats(key)
  let seen = 0
  let mastered = 0
  let toReview = 0
  for (const id of ids) {
    const s = stats[id]
    if (!s) continue
    seen++
    if (s.correct >= RETIRE_AFTER) mastered++
    if (s.lastResult === 'wrong') toReview++
  }
  return { total: ids.length, seen, mastered, toReview }
}

function Tile({ to, title, blurb, ids, k, locked }: { to: string; title: string; blurb: string; ids: string[]; k: ExerciseKey; locked?: boolean }) {
  const t = useT()
  const s = summary(k, ids)
  return (
    <Link to={to} className="tile">
      <h2>{t(title)}</h2>
      <p className="muted">{t(blurb)}</p>
      {locked ? (
        <p className="stats">{t('Beantwoord werkwoorden goed bij Woordenschat om dit te ontgrendelen')}</p>
      ) : (
        <p className="stats">
          {t('{seen}/{total} geoefend · {mastered} beheerst · {review} te herhalen', { seen: s.seen, total: s.total, mastered: s.mastered, review: s.toReview })}
        </p>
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

  return (
    <div className="tiles">
      <Tile to="/vocab" title="Woordenschat" blurb="Woorden, met de/het. Nederlands ⇄ Engels." ids={visibleVocab(vocab.data, getOnlyFrequent()).map((i) => i.id)} k="vocab" />
      <Tile to="/conj/present" title="Vervoeging: tegenwoordige tijd" blurb="O.t.t. van werkwoorden die je kent." ids={verbIds} k="conjPresent" locked={locked} />
      <Tile to="/conj/past" title="Vervoeging: verleden tijd" blurb="O.v.t. van werkwoorden die je kent." ids={verbIds} k="conjPast" locked={locked} />
      <Tile to="/conj/perfect" title="Vervoeging: voltooide tijd" blurb="V.t.t. met hebben / zijn." ids={verbIds} k="conjPerfect" locked={locked} />
      <Tile to="/separable" title="Scheidbare werkwoorden" blurb="Vul de ontbrekende delen in: ik sta … op." ids={separable.data.map((i) => i.id)} k="separable" />
      <Tile to="/particles" title="Modale partikels" blurb="Wat voegen even, toch, wel en nou toe aan een zin?" ids={conceptIds(particles.data)} k="particles" />
      <Tile to="/phrases" title="Uitdrukkingen" blurb="Handige alledaagse uitdrukkingen." ids={phrases.data.map((i) => i.id)} k="phrases" />
    </div>
  )
}
