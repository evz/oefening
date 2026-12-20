import { useState } from 'react'
import type { ExerciseKey } from '../data/types'
import { useLanguage, useT } from '../i18n'
import { exportProgress, importProgress, resetAll, resetExercise } from '../storage/progress'
import { getOnlyFrequent, setLanguage, setOnlyFrequent } from '../storage/settings'

const EXERCISES: { key: ExerciseKey; label: string }[] = [
  { key: 'vocab', label: 'Woordenschat' },
  { key: 'conjPresent', label: 'Vervoeging: tegenwoordige tijd' },
  { key: 'conjPast', label: 'Vervoeging: verleden tijd' },
  { key: 'conjPerfect', label: 'Vervoeging: voltooide tijd' },
  { key: 'separable', label: 'Scheidbare werkwoorden' },
  { key: 'particles', label: 'Modale partikels' },
  { key: 'phrases', label: 'Uitdrukkingen' },
]

export function Settings() {
  const t = useT()
  const lang = useLanguage()
  const [confirm, setConfirm] = useState<ExerciseKey | 'all' | null>(null)
  const [message, setMessage] = useState('')
  const [onlyFrequent, setFrequent] = useState(getOnlyFrequent)

  const doReset = (what: ExerciseKey | 'all') => {
    if (what === 'all') resetAll()
    else resetExercise(what)
    setConfirm(null)
    setMessage(t('Voortgang gewist.'))
  }

  const confirmButtons = (what: ExerciseKey | 'all') =>
    confirm === what ? (
      <span className="row">
        <button className="danger" onClick={() => doReset(what)}>
          {t('Ja, wissen')}
        </button>
        <button onClick={() => setConfirm(null)}>{t('Annuleren')}</button>
      </span>
    ) : (
      <button onClick={() => setConfirm(what)}>{t('Wissen')}</button>
    )

  const download = () => {
    const url = URL.createObjectURL(new Blob([exportProgress()], { type: 'application/json' }))
    const a = document.createElement('a')
    a.href = url
    a.download = 'oefening-progress.json'
    a.click()
    URL.revokeObjectURL(url)
  }

  const upload = async (file: File | undefined) => {
    if (!file) return
    try {
      importProgress(await file.text())
      setMessage(t('Voortgang geïmporteerd.'))
    } catch (e) {
      setMessage(t('Importeren mislukt: {error}', { error: (e as Error).message }))
    }
  }

  return (
    <section className="panel">
      <h2>{t('Instellingen')}</h2>
      <h3>{t('Taal')}</h3>
      <div className="row">
        <button className={lang === 'nl' ? 'primary' : ''} onClick={() => setLanguage('nl')}>
          Nederlands
        </button>
        <button className={lang === 'en' ? 'primary' : ''} onClick={() => setLanguage('en')}>
          English
        </button>
      </div>
      <p className="muted">{t('De taal van de knoppen en uitleg. De oefeningen blijven Nederlands.')}</p>
      <h3>{t('Voortgang')}</h3>
      <p className="muted">
        {t('Je voortgang staat alleen in deze browser. Wissen zet de tellers goed/fout van die oefening terug. Als je Woordenschat wist, worden ook de vervoegingslijsten leeg, want werkwoorden ontgrendel je met je antwoorden bij Woordenschat.')}
      </p>
      <ul className="settings">
        {EXERCISES.map((e) => (
          <li key={e.key}>
            <span>{t(e.label)}</span>
            {confirmButtons(e.key)}
          </li>
        ))}
        <li>
          <strong>{t('Alles')}</strong>
          {confirmButtons('all')}
        </li>
      </ul>
      <h3>{t('Woordenschat')}</h3>
      <label className="toggle">
        <input
          type="checkbox"
          checked={onlyFrequent}
          onChange={(e) => {
            setOnlyFrequent(e.target.checked)
            setFrequent(e.target.checked)
          }}
        />
        {t('Alleen veelvoorkomende woorden oefenen')}
      </label>
      <p className="muted">{t('Uit: ook woorden die alleen in de cursus voorkomen. Je antwoorden bij die woorden blijven bewaard.')}</p>
      <h3>{t('Back-up')}</h3>
      <div className="row">
        <button onClick={download}>{t('Voortgang exporteren')}</button>
        <label className="button">
          {t('Voortgang importeren')}
          <input type="file" accept="application/json" hidden onChange={(e) => upload(e.target.files?.[0])} />
        </label>
      </div>
      {message && (
        <p className="ok" role="status">
          {message}
        </p>
      )}
    </section>
  )
}
