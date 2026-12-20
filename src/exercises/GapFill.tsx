import { Fragment, useMemo, useState } from 'react'
import { Link } from 'react-router-dom'
import type { GapKind, SeparableItem } from '../data/types'
import { useT } from '../i18n'
import { rich } from '../i18n/rich'
import { buildSession } from '../session/buildSession'
import { checkGaps } from '../session/gaps'
import { getStats, recordResult } from '../storage/progress'

const SESSION_SIZE = 10

const KIND_LABELS: Record<GapKind, string> = {
  main: 'Hoofdzin: werkwoord en partikel gescheiden',
  perfect: 'Voltooid deelwoord',
  attached: 'Aaneengeschreven vorm',
}

const fullSentence = (item: SeparableItem) => item.segments.reduce((acc, seg, i) => acc + seg + (item.answers[i] ?? ''), '')

function Explanation() {
  const t = useT()
  return (
    <details className="explain">
      <summary>{t('Hoe werkt een scheidbaar werkwoord?')}</summary>
      <p>
        {rich(t('Bij {verb} is {particle} het scheidbare deel:'), { verb: <strong>opstaan</strong>, particle: <em>op</em> })}
      </p>
      <ul>
        <li>
          <strong>{t('Hoofdzin:')}</strong> {t('het partikel gaat naar het einde.')} <em>Ik sta om zeven uur op.</em>
        </li>
        <li>
          <strong>{t('Bijzin:')}</strong> {t('het werkwoord blijft heel.')} <em>… dat ik om zeven uur opsta.</em>
        </li>
        <li>
          <strong>{t('Voltooid deelwoord:')}</strong> <em>ge-</em> {t('komt tussen partikel en stam.')} <em>Ik ben om zeven uur opgestaan.</em>
        </li>
        <li>
          <strong>{t('Met “te”:')}</strong> <em>te</em> {t('komt ertussen.')} <em>Het is tijd om op te staan.</em>
        </li>
        <li>
          <strong>{t('Onscheidbaar')}</strong> {t('zijn werkwoorden met be-, ge-, her-, ont- of ver-:')} <em>ik verkoop</em>, <em>ik heb verkocht</em>.
        </li>
      </ul>
    </details>
  )
}

export function GapFill({ items }: { items: SeparableItem[] }) {
  const t = useT()
  const byId = useMemo(() => new Map(items.map((i) => [i.id, i])), [items])
  const startSession = () =>
    buildSession(
      items.map((i) => i.id),
      getStats('separable'),
      SESSION_SIZE,
    )

  const [ids, setIds] = useState(startSession)
  const [index, setIndex] = useState(0)
  const [inputs, setInputs] = useState<string[]>([])
  const [checked, setChecked] = useState<boolean[] | null>(null)
  const [score, setScore] = useState(0)
  const [misses, setMisses] = useState<SeparableItem[]>([])

  const item = byId.get(ids[index])

  const finish = (cells: boolean[]) => {
    if (!item) return
    const ok = cells.every(Boolean)
    recordResult('separable', item.id, ok)
    if (ok) setScore((s) => s + 1)
    else setMisses((m) => [...m, item])
    setChecked(cells)
  }

  const submit = (e: React.FormEvent) => {
    e.preventDefault()
    if (checked || !item) return
    if (inputs.every((v) => !v?.trim())) return
    finish(checkGaps(inputs, item.answers))
  }

  const giveUp = () => {
    if (checked || !item) return
    finish(item.answers.map(() => false))
  }

  const next = () => {
    setInputs([])
    setChecked(null)
    setIndex((i) => i + 1)
  }

  const restart = () => {
    setIds(startSession())
    setIndex(0)
    setInputs([])
    setChecked(null)
    setScore(0)
    setMisses([])
  }

  if (ids.length === 0) return <p>{t('Nog niets om te oefenen.')}</p>

  if (!item) {
    return (
      <section className="panel">
        <h2>{t('Sessie voltooid')}</h2>
        <p className="big">
          {t('{score} / {total} goed', { score, total: ids.length })}
        </p>
        {misses.length > 0 && (
          <>
            <h3>{t('Om te herhalen')}</h3>
            <ul className="misses">
              {misses.map((m, i) => (
                <li key={i}>
                  <strong>{fullSentence(m)}</strong> <span className="muted">({m.verb})</span>
                </li>
              ))}
            </ul>
          </>
        )}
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
      <Explanation />
      <div className="progress">
        <div style={{ width: `${(index / ids.length) * 100}%` }} />
      </div>
      <p className="muted">
        {t('Scheidbare werkwoorden')} · {index + 1}/{ids.length}
      </p>
      <p className="muted">
        <strong>{item.verb}</strong> — {item.en} · {t(KIND_LABELS[item.kind])}
        {item.hint ? ` (${t(item.hint)})` : ''}
      </p>
      <form onSubmit={submit} className="gapform" key={item.id}>
        <p className="sentence">
          {item.segments.map((seg, i) => (
            <Fragment key={i}>
              {seg}
              {i < item.answers.length && (
                <input
                  className={`gap ${checked ? (checked[i] ? 'good' : 'bad') : ''}`}
                  style={{ width: `${Math.max(item.answers[i].length, 4) + 3}ch` }}
                  autoFocus={i === 0}
                  value={inputs[i] ?? ''}
                  onChange={(e) => setInputs((prev) => item.answers.map((_, j) => (j === i ? e.target.value : (prev[j] ?? ''))))}
                  readOnly={!!checked}
                  autoCapitalize="off"
                  autoCorrect="off"
                  autoComplete="off"
                  spellCheck={false}
                  aria-label={t('Gat {n}', { n: i + 1 })}
                />
              )}
            </Fragment>
          ))}
        </p>
        <p className="muted translation">{item.translation}</p>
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
        <div className="feedback" role="status">
          <p className={checked.every(Boolean) ? 'ok' : ''}>{checked.every(Boolean) ? t('✓ Goed') : <>{t('Goed antwoord:')} <strong>{fullSentence(item)}</strong></>}</p>
          <button className="primary" autoFocus onClick={next}>
            {t('Volgende')}
          </button>
        </div>
      )}
    </section>
  )
}
