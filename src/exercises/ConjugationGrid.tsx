import { useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import { PERSONS, type ExerciseKey, type Tense, type VocabItem } from '../data/types'
import { useT } from '../i18n'
import { rich } from '../i18n/rich'
import { matchesExact, perfectAnswers } from '../session/answer'
import { buildSession } from '../session/buildSession'
import { getStats, recordResult, unlockedVerbIds } from '../storage/progress'

const SESSION_SIZE = 10

const TITLES: Record<Tense, string> = {
  present: 'Tegenwoordige tijd (o.t.t.)',
  past: 'Verleden tijd (o.v.t.)',
  perfect: 'Voltooide tijd (v.t.t.)',
}
const KEYS: Record<Tense, ExerciseKey> = { present: 'conjPresent', past: 'conjPast', perfect: 'conjPerfect' }

/** Accepted answers per person row (index-aligned with PERSONS). */
function expectedFor(verb: VocabItem, tense: Tense): string[][] {
  const c = verb.conj!
  if (tense === 'perfect') {
    return PERSONS.map((_, i) => perfectAnswers(c.perfect.aux, c.perfect.participle, i))
  }
  return PERSONS.map((p) => [c[tense][p]])
}

function poolFor(items: VocabItem[]): VocabItem[] {
  const unlocked = new Set(unlockedVerbIds())
  return items.filter((i) => i.conj && unlocked.has(i.id))
}

function Help({ tense }: { tense: Tense }) {
  const t = useT()
  return (
    <details className="explain">
      <summary>{t('Hoe werkt deze oefening?')}</summary>
      <ul>
        <li>{t('Je ziet een werkwoord. Vul voor elke persoon de goede vorm in en druk op Controleer. Hoofdletters en spaties tellen niet mee, spelling wel.')}</li>
        <li>{t('Werkwoorden verschijnen hier pas nadat je ze goed hebt beantwoord bij Woordenschat. In het begin is de lijst dus klein; die groeit als je meer woorden oefent.')}</li>
        <li>{t('Een scheidbaar werkwoord schrijf je als twee woorden in één vak: de persoonsvorm en het losse deel, bijvoorbeeld “bel op” voor opbellen.')}</li>
        <li>{t('Staat er na het controleren een rood vak? Dan staat de goede vorm eronder. Met “Ik weet het niet” zie je alle vormen meteen.')}</li>
      </ul>
      {tense === 'present' && (
        <>
          <h4>{t('Tegenwoordige tijd')}</h4>
          <ul>
            <li>{rich(t('{ik}: de stam van het werkwoord (infinitief zonder -en): werken → werk. Let op de spelling: maken → maak, lopen → loop.'), { ik: <strong>ik</strong> })}</li>
            <li>{rich(t('{jij}, {u}, {hij}: stam + -t (werkt). Eindigt de stam al op een -t, dan komt er niets bij (hij praat, hij zit).'), { jij: <strong>jij</strong>, u: <strong>u</strong>, hij: <strong>hij/zij/het</strong> })}</li>
            <li>{rich(t('{wij}, {jullie}, {zij}: de infinitief (werken).'), { wij: <strong>wij</strong>, jullie: <strong>jullie</strong>, zij: <strong>zij</strong> })}</li>
            <li>{t('Onregelmatig: zijn (ben, bent, is, zijn), hebben (heb, hebt/heeft, hebben), kunnen, willen, zullen, mogen, gaan, staan, slaan, doen, zien.')}</li>
          </ul>
        </>
      )}
      {tense === 'past' && (
        <>
          <h4>{t('Verleden tijd')}</h4>
          <ul>
            <li>{t('Regelmatige werkwoorden: stam + -te (enkelvoud) of -ten (meervoud), of stam + -de / -den.')}</li>
            <li>{rich(t('’t kofschip: eindigt de stam van de infinitief (zonder -en) op {letters}? Dan -te(n), anders -de(n). Werken → werkte (stam werk), bellen → belde (stam bel), leven → leefde (stam lev).'), { letters: <strong>t, k, f, s, ch, p</strong> })}</li>
            <li>{t('Sterke (onregelmatige) werkwoorden veranderen de klinker: nemen → nam, wij namen. Die moet je uit je hoofd leren.')}</li>
            <li>{t('In het enkelvoud is de vorm voor ik, jij, u en hij hetzelfde. Wij, jullie en zij krijgen -en (meervoud).')}</li>
          </ul>
        </>
      )}
      {tense === 'perfect' && (
        <>
          <h4>{t('Voltooide tijd')}</h4>
          <ul>
            <li>{t('Je maakt hem met hebben of zijn plus het voltooid deelwoord: ik heb gewerkt, ik ben gegaan.')}</li>
            <li>{t('Typ de hele vorm in één vak: “heb gewerkt”, “ben gegaan”. Hebben: heb, hebt, heeft, heeft, hebben, hebben, hebben. Zijn: ben, bent, bent, is, zijn, zijn, zijn.')}</li>
            <li>{t('Zijn gebruik je vooral bij bewegen en veranderen (gaan, komen, vallen, blijven, worden) en bij zijn zelf. Kan een werkwoord met allebei (bijvoorbeeld zwemmen), dan is elk van de twee goed.')}</li>
            <li>{t('Regelmatig: ge- + stam + -t of -d (gewerkt, gebeld; ’t kofschip). Sterk: ge- + stam met klinkerwisseling + -en (genomen, geslagen).')}</li>
            <li>{t('Geen ge- bij werkwoorden met be-, ge-, her-, ont- of ver- (begonnen, vergeten). Bij scheidbare werkwoorden staat ge- in het midden: opgebeld, meegenomen.')}</li>
          </ul>
        </>
      )}
    </details>
  )
}

export function ConjugationGrid({ tense, items }: { tense: Tense; items: VocabItem[] }) {
  const t = useT()
  const key = KEYS[tense]
  const startSession = () => {
    const pool = poolFor(items)
    return buildSession(
      pool.map((v) => v.id),
      getStats(key),
      SESSION_SIZE,
    )
  }
  const byId = useMemo(() => new Map(items.map((i) => [i.id, i])), [items])

  const [ids, setIds] = useState(startSession)
  const [index, setIndex] = useState(0)
  const [answers, setAnswers] = useState<string[]>(() => PERSONS.map(() => ''))
  const [checked, setChecked] = useState<boolean[] | null>(null)
  const [score, setScore] = useState(0)

  const verb = byId.get(ids[index])
  const expected = useMemo(() => (verb ? expectedFor(verb, tense) : []), [verb, tense])

  const resetCard = () => {
    setAnswers(PERSONS.map(() => ''))
    setChecked(null)
  }

  const submit = (e: React.FormEvent) => {
    e.preventDefault()
    if (checked || !verb) return
    const cells = expected.map((exp, i) => matchesExact(answers[i], exp))
    const ok = cells.every(Boolean)
    recordResult(key, verb.id, ok)
    if (ok) setScore((s) => s + 1)
    setChecked(cells)
  }

  const giveUp = () => {
    if (checked || !verb) return
    recordResult(key, verb.id, false)
    setChecked(PERSONS.map(() => false))
  }

  const next = () => {
    resetCard()
    setIndex((i) => i + 1)
  }

  const restart = () => {
    setIds(startSession())
    setIndex(0)
    setScore(0)
    resetCard()
  }

  if (ids.length === 0) {
    return (
      <section className="panel">
        <h2>{t(TITLES[tense])}</h2>
        <p>{rich(t('Werkwoorden verschijnen hier zodra je ze goed hebt beantwoord bij {link}.'), { link: <Link to="/vocab">{t('Woordenschat')}</Link> })}</p>
        <Help tense={tense} />
      </section>
    )
  }

  if (!verb) {
    return (
      <section className="panel">
        <h2>{t('Sessie voltooid')}</h2>
        <p className="big">
          {t('{score} / {total} werkwoorden helemaal goed', { score, total: ids.length })}
        </p>
        <div className="row">
          <button className="primary" onClick={restart}>
            {t('Nieuwe sessie')}
          </button>
          <Link className="button" to="/">
            {t('Start')}
          </Link>
        </div>
      </section>
    )
  }

  return (
    <section className="panel">
      <Help tense={tense} />
      <div className="progress">
        <div style={{ width: `${(index / ids.length) * 100}%` }} />
      </div>
      <p className="muted">
        {t(TITLES[tense])} · {index + 1}/{ids.length}
      </p>
      <div className="card">
        <div className="prompt">{verb.nl}</div>
        <div className="muted">{verb.en[0]}</div>
      </div>
      <form onSubmit={submit} className="grid">
        {PERSONS.map((p, i) => (
          <label key={p} className="cell">
            <span className="person">{p}</span>
            <input
              autoFocus={i === 0}
              value={answers[i]}
              onChange={(e) => setAnswers((a) => a.map((v, j) => (j === i ? e.target.value : v)))}
              readOnly={!!checked}
              className={checked ? (checked[i] ? 'good' : 'bad') : ''}
              autoCapitalize="off"
              autoCorrect="off"
              autoComplete="off"
              spellCheck={false}
            />
            {checked && !checked[i] && <span className="fix">{expected[i].join(' / ')}</span>}
          </label>
        ))}
        {!checked && (
          <div className="row">
            <button type="submit" className="primary">
              {t('Controleer')}
            </button>
            <button type="button" onClick={giveUp}>
              {t('Ik weet het niet')}
            </button>
          </div>
        )}
      </form>
      {checked && (
        <div className="feedback">
          <p className={checked.every(Boolean) ? 'ok' : ''}>{checked.every(Boolean) ? t('✓ Alles goed') : t('Niet helemaal — de verbeteringen staan hierboven.')}</p>
          <button className="primary" autoFocus onClick={next}>
            {t('Volgende')}
          </button>
        </div>
      )}
    </section>
  )
}
