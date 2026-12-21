import { NavLink, Route, Routes, useParams } from 'react-router-dom'
import { useState } from 'react'
import { useParticles, usePhrases, useSeparable, useVocab } from './data/load'
import type { Tense } from './data/types'
import { ConjugationGrid } from './exercises/ConjugationGrid'
import { phraseDeck, visibleVocab, vocabDeck } from './exercises/decks'
import { Flashcards } from './exercises/Flashcards'
import { GapFill } from './exercises/GapFill'
import { ParticleLearn } from './exercises/particles/ParticleLearn'
import { ParticlePractice } from './exercises/particles/ParticlePractice'
import { useLanguage, useT } from './i18n'
import { About } from './pages/About'
import { Home } from './pages/Home'
import { Settings } from './pages/Settings'
import { masteryBar } from './session/mastery'
import { getStats } from './storage/progress'
import { getOnlyFrequent, setLanguage, setOnlyFrequent } from './storage/settings'

function Loading({ error }: { error: string | null }) {
  const t = useT()
  return error ? <p className="bad">{error}</p> : <p className="muted">{t('Laden…')}</p>
}

function VocabPage() {
  const t = useT()
  const { data, error } = useVocab()
  const [onlyFrequent, setFrequent] = useState(getOnlyFrequent)
  if (!data) return <Loading error={error} />
  return (
    <>
      <label className="toggle">
        <input
          type="checkbox"
          checked={onlyFrequent}
          onChange={(e) => {
            setOnlyFrequent(e.target.checked)
            setFrequent(e.target.checked)
          }}
        />
        {t('Alleen veelvoorkomende woorden ({n} van {total})', { n: visibleVocab(data, true).length, total: data.length })}
      </label>
      <Flashcards key={String(onlyFrequent)} deck={vocabDeck(data, onlyFrequent)} />
    </>
  )
}

function PhrasesPage() {
  const { data, error } = usePhrases()
  return data ? <Flashcards deck={phraseDeck(data)} /> : <Loading error={error} />
}

function ParticlesPage() {
  const t = useT()
  const { data, error } = useParticles()
  const [tab, setTab] = useState<'learn' | 'practice'>(() => (Object.keys(getStats('particles')).length > 0 ? 'practice' : 'learn'))
  if (!data) return <Loading error={error} />
  return (
    <>
      <details className="explain">
        <summary>{t('Hoe wordt dit geteld?')}</summary>
        <p>{t('Je oefent onderdelen, geen losse zinnen. Een onderdeel is één vaardigheid, bijvoorbeeld de functie van “toch” herkennen of kiezen welk woord in een zin past. Bij hetzelfde onderdeel krijg je steeds een andere zin.')}</p>
        <p>{t('Een onderdeel telt als beheerst na {bar} goede antwoorden. Antwoord je fout, dan komt het onderdeel eerder terug.', { bar: masteryBar('particles') })}</p>
      </details>
      <div className="tabs" role="tablist">
        <button role="tab" aria-selected={tab === 'learn'} className={tab === 'learn' ? 'active' : ''} onClick={() => setTab('learn')}>
          {t('Leren')}
        </button>
        <button role="tab" aria-selected={tab === 'practice'} className={tab === 'practice' ? 'active' : ''} onClick={() => setTab('practice')}>
          {t('Oefenen')}
        </button>
      </div>
      {tab === 'learn' ? <ParticleLearn data={data} /> : <ParticlePractice data={data} />}
    </>
  )
}

function SeparablePage() {
  const { data, error } = useSeparable()
  return data ? <GapFill items={data} /> : <Loading error={error} />
}

function ConjPage() {
  const t = useT()
  const { tense } = useParams()
  const { data, error } = useVocab()
  if (tense !== 'present' && tense !== 'past' && tense !== 'perfect') return <p className="bad">{t('Onbekende tijd.')}</p>
  return data ? <ConjugationGrid key={tense} tense={tense as Tense} items={data} /> : <Loading error={error} />
}

export default function App() {
  const t = useT()
  const lang = useLanguage()
  return (
    <>
      <header>
        <NavLink to="/" className="brand">
          Oefening
        </NavLink>
        <nav>
          <NavLink to="/vocab">{t('Woordenschat')}</NavLink>
          <NavLink to="/conj/present">{t('O.t.t.')}</NavLink>
          <NavLink to="/conj/past">{t('O.v.t.')}</NavLink>
          <NavLink to="/conj/perfect">{t('V.t.t.')}</NavLink>
          <NavLink to="/separable">{t('Scheidbaar')}</NavLink>
          <NavLink to="/particles">{t('Partikels')}</NavLink>
          <NavLink to="/phrases">{t('Uitdrukkingen')}</NavLink>
          <NavLink to="/settings">{t('Instellingen')}</NavLink>
        </nav>
        <button className="lang" onClick={() => setLanguage(lang === 'nl' ? 'en' : 'nl')} aria-label={lang === 'nl' ? 'Switch to English' : 'Schakel over naar Nederlands'}>
          {lang === 'nl' ? 'EN' : 'NL'}
        </button>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/vocab" element={<VocabPage />} />
          <Route path="/phrases" element={<PhrasesPage />} />
          <Route path="/separable" element={<SeparablePage />} />
          <Route path="/particles" element={<ParticlesPage />} />
          <Route path="/conj/:tense" element={<ConjPage />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="/about" element={<About />} />
          <Route path="*" element={<p>{t('Pagina niet gevonden.')}</p>} />
        </Routes>
      </main>
      <footer>
        <NavLink to="/about">{t('Over & bronnen')}</NavLink>
      </footer>
    </>
  )
}
