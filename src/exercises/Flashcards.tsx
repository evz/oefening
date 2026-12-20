import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useT } from '../i18n'
import { buildSession } from '../session/buildSession'
import { getStats, recordResult } from '../storage/progress'
import type { Deck, Direction } from './decks'

const SESSION_SIZE = 50

interface Entry {
  id: string
  dir: Direction
}

interface Miss {
  prompt: string
  answer: string
}

function newSession(deck: Deck): Entry[] {
  return buildSession(deck.ids, getStats(deck.key), SESSION_SIZE).map((id) => ({
    id,
    dir: Math.random() < 0.5 ? 'nl2en' : 'en2nl',
  }))
}

export function Flashcards({ deck }: { deck: Deck }) {
  const t = useT()
  const [entries, setEntries] = useState(() => newSession(deck))
  const [index, setIndex] = useState(0)
  const [input, setInput] = useState('')
  const [wrong, setWrong] = useState(false)
  const [last, setLast] = useState<string | null>(null)
  const [misses, setMisses] = useState<Miss[]>([])
  const [score, setScore] = useState(0)

  const done = index >= entries.length
  const entry = entries[index]
  const card = !done ? deck.card(entry.id, entry.dir) : null

  const next = () => {
    setWrong(false)
    setInput('')
    setIndex((i) => i + 1)
  }

  const submit = (e: React.FormEvent) => {
    e.preventDefault()
    if (!card || wrong) return
    if (input.trim() === '') return
    const ok = card.check(input)
    recordResult(deck.key, entry.id, ok)
    if (ok) {
      setScore((s) => s + 1)
      setLast(`✓ ${card.display}`)
      next()
    } else {
      setMisses((m) => [...m, { prompt: card.prompt, answer: card.display }])
      setLast(null)
      setWrong(true)
    }
  }

  const giveUp = () => {
    if (!card || wrong) return
    recordResult(deck.key, entry.id, false)
    setMisses((m) => [...m, { prompt: card.prompt, answer: card.display }])
    setLast(null)
    setWrong(true)
  }

  const restart = () => {
    setEntries(newSession(deck))
    setIndex(0)
    setInput('')
    setWrong(false)
    setLast(null)
    setMisses([])
    setScore(0)
  }

  if (entries.length === 0) return <p>{t('Nog niets om te oefenen.')}</p>

  if (done) {
    return (
      <section className="panel">
        <h2>{t('Sessie voltooid')}</h2>
        <p className="big">
          {t('{score} / {total} goed', { score, total: entries.length })}
        </p>
        {misses.length > 0 && (
          <>
            <h3>{t('Om te herhalen')}</h3>
            <ul className="misses">
              {misses.map((m, i) => (
                <li key={i}>
                  <span>{m.prompt}</span> → <strong>{m.answer}</strong>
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
      <div className="progress" aria-label={t('voortgang')}>
        <div style={{ width: `${(index / entries.length) * 100}%` }} />
      </div>
      <p className="muted">
        {t(deck.title)} · {index + 1}/{entries.length} · {entry.dir === 'nl2en' ? t('Nederlands → Engels') : t('Engels → Nederlands')}
      </p>
      <div className="card">
        <div className="prompt">{card!.prompt}</div>
        {card!.note && <div className="muted">({card!.note})</div>}
      </div>
      <form onSubmit={submit}>
        <input
          key={index}
          autoFocus
          value={input}
          onChange={(e) => setInput(e.target.value)}
          readOnly={wrong}
          className={wrong ? 'bad' : ''}
          placeholder={entry.dir === 'nl2en' ? t('Engels…') : t('Nederlands…')}
          autoCapitalize="off"
          autoCorrect="off"
          autoComplete="off"
          spellCheck={false}
          aria-label={t('Jouw antwoord')}
        />
        {!wrong && (
          <>
            <button type="submit" className="primary">
              {t('Controleer')}
            </button>
            <button type="button" onClick={giveUp}>
              {t('Ik weet het niet')}
            </button>
          </>
        )}
      </form>
      {wrong && (
        <div className="feedback" role="alert">
          <p>
            {t('Goed antwoord:')} <strong>{card!.display}</strong>
          </p>
          {card!.example && (
            <p className="example">
              {card!.example.nl}
              <br />
              <span className="muted">{card!.example.en}</span>
            </p>
          )}
          <button className="primary" autoFocus onClick={next}>
            {t('Volgende')}
          </button>
        </div>
      )}
      {last && !wrong && <p className="ok">{last}</p>}
    </section>
  )
}
