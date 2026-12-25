import { useT } from '../i18n'
import { rich } from '../i18n/rich'

export function About() {
  const t = useT()
  const a = (href: string, label: string) => <a href={href}>{label}</a>
  const cc = {
    by4: a('https://creativecommons.org/licenses/by-sa/4.0/', 'CC BY-SA 4.0'),
    by2fr: a('https://creativecommons.org/licenses/by/2.0/fr/', 'CC BY 2.0 FR'),
    by3: a('https://creativecommons.org/licenses/by-sa/3.0/', 'CC BY-SA 3.0'),
  }
  const tatoeba = a('https://tatoeba.org/', 'Tatoeba')
  return (
    <section className="panel prose">
      <h2>{t('Over & bronnen')}</h2>
      <p>
        {t('Oefening is een kleine statische website om Nederlands te oefenen. Alles draait in je browser en je voortgang wordt lokaal op je eigen apparaat opgeslagen.')}
      </p>
      <h3>{t('Gegevens')}</h3>
      <ul>
        <li>
          {t('Woordenlijst: de woordenschat volgt de woordenlijst van een cursusboek Nederlands; alleen de woorden en hun de/het zijn daaruit overgenomen. Een aantal veelvoorkomende werkwoorden is zelf toegevoegd.')}
        </li>
        <li>
          {rich(t('Vertalingen, geslacht van zelfstandige naamwoorden en werkwoordsvervoegingen: {kaikki}-uittreksels van het {wiktionary}, onder {license}, met enkele handmatige correcties.'), {
            kaikki: a('https://kaikki.org/', 'kaikki.org'),
            wiktionary: a('https://en.wiktionary.org/', t('Engelse Wiktionary')),
            license: cc.by4,
          })}
        </li>
        <li>{rich(t('Voorbeeldzinnen: bijdragers van {tatoeba}, onder {license}; enkele uit Wiktionary.'), { tatoeba, license: cc.by2fr })}</li>
        <li>
          {rich(t('Modale partikels: voorbeeldzinnen van {tatoeba} en van de door gebruikers ingezonden zinnen van {commonvoice} (CC0), met functies en toelichting in het Engels die handmatig zijn nagekeken; een paar zinnen zijn zelf geschreven.'), {
            tatoeba,
            commonvoice: a('https://commonvoice.mozilla.org/', 'Common Voice'),
          })}
        </li>
        <li>
          {t('Gesprekszinnen: losse regels uit de ondertitels (TT888) van Flikken Maastricht en Flikken Rotterdam, © AVROTROS / NPO. Ze worden hier als korte citaten getoond, steeds met de aflevering erbij.')}
        </li>
        <li>
          {rich(t('Uitdrukkingen: de {wikivoyage}, onder {license}, plus veelgebruikte uitdrukkingen uit de cursuswoordenlijst.'), {
            wikivoyage: a('https://en.wikivoyage.org/wiki/Dutch_phrasebook', 'Wikivoyage Dutch phrasebook'),
            license: cc.by3,
          })}
        </li>
      </ul>
    </section>
  )
}
