import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import type { ParticleData } from '../../data/types'
import { useT } from '../../i18n'
import { recordResult } from '../../storage/progress'
import { type Card, makeSession } from './cards'
import { isNpo } from '../../data/credit'
import { Credit } from '../Credit'
import { Highlighted } from './Highlighted'

const SESSION_SIZE = 12

const QUESTION: Record<Card['kind'], string> = {
  function: 'Wat doet het gemarkeerde woord in deze zin?',
  fits: 'Welk woord past hier het best?',
  set: 'Welke versie past bij deze omschrijving?',
  which: 'Welke zin past bij deze functie?',
}

function Explanation({ card }: { card: Card }) {
  const t = useT()
  return (
    <div className="explain-box">
      {card.kind === 'set' && (
        <>
          <p>{card.question.explanation}</p>
          <ul>
            {card.set.variants.map((v) => (
              <li key={v.id} className={v.id === card.answer ? 'ok' : ''}>
                {v.text} <span className="muted">— {v.gloss}</span>
              </li>
            ))}
          </ul>
        </>
      )}
      {card.kind === 'which' && (
        <>
          <ul>
            {card.options.map((o) => (
              <li key={o.value} className={o.value === card.answer ? 'ok' : ''}>
                <Highlighted sentence={o.label} particle={o.highlight!} /> <span className="muted">— {card.info[o.value].label}</span>
              </li>
            ))}
          </ul>
          {card.example.note && <p className="muted">→ {card.example.note}</p>}
        </>
      )}
      {(card.kind === 'function' || card.kind === 'fits') && (
        <p>
          <Highlighted sentence={card.example.sentence} particle={card.example.particle} />
          {card.example.reviewed === false && (
            <>
              {' '}
              <span className="chip" title={t('Dit voorbeeld is automatisch gelabeld en niet door een mens nagekeken.')}>
                {t('automatisch gelabeld')}
              </span>
            </>
          )}
          {card.example.translation && (
            <>
              <br />
              <span className="muted">{card.example.translation}</span>
            </>
          )}
          {card.example.note && (
            <>
              <br />
              <span className="muted">→ {card.example.note}</span>
            </>
          )}
          {isNpo(card.example.src) && (
            <>
              <br />
              <Credit src={card.example.src} />
            </>
          )}
        </p>
      )}
      <p>
        <strong>{card.fn.label}.</strong> {card.fn.description}
        {card.fn.english && <span className="muted"> {t('Vaak:')} {card.fn.english}.</span>}
      </p>
    </div>
  )
}

export function ParticlePractice({ data }: { data: ParticleData }) {
  const t = useT()
  const [cards, setCards] = useState(() => makeSession(data, SESSION_SIZE))
  const [index, setIndex] = useState(0)
  const [chosen, setChosen] = useState<string | null>(null)
  const [score, setScore] = useState(0)
  const [misses, setMisses] = useState<Card[]>([])

  const card = cards[index]
  const answered = chosen !== null

  const answer = (value: string) => {
    if (!card || answered) return
    const ok = value === card.answer
    recordResult('particles', card.concept, ok)
    if (ok) setScore((s) => s + 1)
    else setMisses((m) => [...m, card])
    setChosen(value)
  }

  const next = () => {
    setChosen(null)
    setIndex((i) => i + 1)
  }

  const restart = () => {
    setCards(makeSession(data, SESSION_SIZE))
    setIndex(0)
    setChosen(null)
    setScore(0)
    setMisses([])
  }

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (!card || answered) return
      const n = Number(e.key)
      if (n >= 1 && n <= card.options.length) answer(card.options[n - 1].value)
    }
    window.addEventListener('keydown', onKey)
    return () => window.removeEventListener('keydown', onKey)
  })

  if (cards.length === 0) return <p>{t('Nog niets om te oefenen.')}</p>

  if (!card) {
    return (
      <section className="panel">
        <h2>{t('Sessie voltooid')}</h2>
        <p className="big">
          {t('{score} / {total} goed', { score, total: cards.length })}
        </p>
        {misses.length > 0 && (
          <>
            <h3>{t('Om te herhalen')}</h3>
            <ul className="misses">
              {misses.map((m, i) => (
                <li key={i}>
                  {m.kind === 'set' ? m.question.q : m.example.sentence} → <strong>{m.kind === 'fits' ? m.answer : m.fn.label}</strong>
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
      <div className="progress">
        <div style={{ width: `${(index / cards.length) * 100}%` }} />
      </div>
      <p className="muted">
        {t('Modale partikels')} · {index + 1}/{cards.length}
      </p>
      <p className="muted">{t(QUESTION[card.kind])}</p>
      <div className="card">
        {card.kind === 'function' && (
          <div className="prompt small">
            <Highlighted sentence={card.example.sentence} particle={card.example.particle} />
          </div>
        )}
        {card.kind === 'fits' && <div className="prompt small">{card.blanked}</div>}
        {card.kind === 'set' && <div className="prompt small">{card.question.q}</div>}
        {card.kind === 'which' && (
          <div className="prompt small">
            <strong>{card.particle}</strong>: {card.fn.label}
            <div className="muted small-text">{card.fn.description}</div>
          </div>
        )}
      </div>
      <div className="options">
        {card.options.map((o, i) => (
          <button
            key={o.value}
            className={`option ${answered ? (o.value === card.answer ? 'correct' : o.value === chosen ? 'wrong' : 'dim') : ''}`}
            onClick={() => answer(o.value)}
            disabled={answered}
          >
            <span className="key">{i + 1}</span> {o.highlight ? <Highlighted sentence={o.label} particle={o.highlight} /> : o.label}
          </button>
        ))}
      </div>
      {!answered && (
        <div className="row">
          <button onClick={() => answer('')}>{t('Ik weet het niet')}</button>
        </div>
      )}
      {answered && (
        <div className="feedback" role="status">
          <p className={chosen === card.answer ? 'ok' : ''}>{chosen === card.answer ? t('✓ Goed') : t('Niet helemaal.')}</p>
          <Explanation card={card} />
          <button className="primary" autoFocus onClick={next}>
            {t('Volgende')}
          </button>
        </div>
      )}
    </section>
  )
}
