import type { ParticleData, ParticleFunction } from '../../data/types'
import { isNpo } from '../../data/credit'
import { useT } from '../../i18n'
import { Credit } from '../Credit'
import { Highlighted } from './Highlighted'

const KIND: Record<ParticleFunction['kind'], string> = { particle: 'partikel', adverb: 'bijwoord', not_particle: 'geen partikel' }

export function ParticleLearn({ data }: { data: ParticleData }) {
  const t = useT()
  return (
    <div className="learn">
      <p className="muted">
        {t('Modale partikels voegen weinig toe aan de inhoud van een zin, maar veel aan de toon. Per woord staan hieronder de functies, de signalen om ze te herkennen en echte voorbeelden.')}
      </p>
      {data.particles.map((p, i) => (
        <details key={p.id} className="particle" open={i === 0}>
          <summary>
            <strong>{p.id}</strong> <span className="muted">{p.summary}</span>
          </summary>
          {p.functions.map((f) => {
            const examples = data.examples.filter((e) => e.function === f.id && e.reviewed !== false).slice(0, 2)
            return (
              <section key={f.id} className="function">
                <h4>
                  {f.label} <span className={`chip ${f.kind}`}>{t(KIND[f.kind])}</span>
                </h4>
                <p>{f.description}</p>
                {f.cues && (
                  <p className="muted">
                    <strong>{t('Signalen:')}</strong> {f.cues}
                  </p>
                )}
                {f.english && (
                  <p className="muted">
                    <strong>{t('Vaak:')}</strong> {f.english}
                  </p>
                )}
                {examples.map((e) => (
                  <blockquote key={e.id}>
                    <Highlighted sentence={e.sentence} particle={e.particle} />
                    {e.translation && <div className="muted">{e.translation}</div>}
                    {e.note && <div className="muted">→ {e.note}</div>}
                    {isNpo(e.src) && (
                      <div>
                        <Credit src={e.src} />
                      </div>
                    )}
                  </blockquote>
                ))}
              </section>
            )
          })}
        </details>
      ))}
    </div>
  )
}
