/** English for every Dutch UI string. The key is the Dutch source text. */
export const EN: Record<string, string> = {
  // shared
  'Laden…': 'Loading…',
  'Nog niets om te oefenen.': 'Nothing to practise yet.',
  'Sessie voltooid': 'Session complete',
  '{score} / {total} goed': '{score} / {total} correct',
  'Om te herhalen': 'To review',
  'Nieuwe sessie': 'New session',
  Start: 'Home',
  Controleer: 'Check',
  'Ik weet het niet': "I don't know",
  'Goed antwoord:': 'Correct answer:',
  Volgende: 'Next',
  voortgang: 'progress',
  'Jouw antwoord': 'Your answer',
  'Nederlands → Engels': 'Dutch → English',
  'Engels → Nederlands': 'English → Dutch',
  'Engels…': 'English…',
  'Nederlands…': 'Dutch…',
  '✓ Goed': '✓ Correct',
  'Niet helemaal.': 'Not quite.',
  'Vaak:': 'Often:',
  // navigation and app
  Woordenschat: 'Vocabulary',
  'O.t.t.': 'Present',
  'O.v.t.': 'Past',
  'V.t.t.': 'Perfect',
  Scheidbaar: 'Separable',
  Partikels: 'Particles',
  Uitdrukkingen: 'Phrases',
  Instellingen: 'Settings',
  'Over & bronnen': 'About & credits',
  'Pagina niet gevonden.': 'Page not found.',
  'Onbekende tijd.': 'Unknown tense.',
  Leren: 'Learn',
  Oefenen: 'Practise',
  'Alleen veelvoorkomende woorden ({n} van {total})': 'Only common words ({n} of {total})',
  // home
  'Woorden, met de/het. Nederlands ⇄ Engels.': 'Words, with de/het. Dutch ⇄ English.',
  'Vervoeging: tegenwoordige tijd': 'Conjugation: present tense',
  'O.t.t. van werkwoorden die je kent.': 'Present tense of verbs you know.',
  'Vervoeging: verleden tijd': 'Conjugation: simple past',
  'O.v.t. van werkwoorden die je kent.': 'Simple past of verbs you know.',
  'Vervoeging: voltooide tijd': 'Conjugation: perfect tense',
  'V.t.t. met hebben / zijn.': 'Perfect tense with hebben / zijn.',
  'Scheidbare werkwoorden': 'Separable verbs',
  'Vul de ontbrekende delen in: ik sta … op.': 'Fill in the missing parts: ik sta … op.',
  'Modale partikels': 'Modal particles',
  'Wat voegen even, toch, wel en nou toe aan een zin?': 'What do even, toch, wel and nou add to a sentence?',
  'Handige alledaagse uitdrukkingen.': 'Useful everyday phrases.',
  'Beantwoord werkwoorden goed bij Woordenschat om dit te ontgrendelen': 'Answer verbs correctly in Vocabulary to unlock this',
  '{seen}/{total} {unit} geoefend · {mastered} beheerst · {review} te herhalen': '{seen}/{total} {unit} practised · {mastered} mastered · {review} to review',
  woorden: 'words',
  werkwoorden: 'verbs',
  zinnen: 'sentences',
  onderdelen: 'skills',
  uitdrukkingen: 'phrases',
  '{total} van {all} werkwoorden ontgrendeld': '{total} of {all} verbs unlocked',
  'Hoe wordt dit geteld?': 'How is this counted?',
  'Je oefent onderdelen, geen losse zinnen. Een onderdeel is één vaardigheid, bijvoorbeeld de functie van “toch” herkennen of kiezen welk woord in een zin past. Bij hetzelfde onderdeel krijg je steeds een andere zin.':
    'You practise skills, not individual sentences. A skill is one ability, for example recognising what “toch” does, or choosing which word fits a sentence. For the same skill you get a different sentence each time.',
  'Een onderdeel telt als beheerst na {bar} goede antwoorden. Antwoord je fout, dan komt het onderdeel eerder terug.':
    'A skill counts as mastered after {bar} correct answers. If you answer wrongly, the skill comes back sooner.',
  // conjugation
  'Tegenwoordige tijd (o.t.t.)': 'Present tense (o.t.t.)',
  'Verleden tijd (o.v.t.)': 'Simple past (o.v.t.)',
  'Voltooide tijd (v.t.t.)': 'Perfect tense (v.t.t.)',
  'Werkwoorden verschijnen hier zodra je ze goed hebt beantwoord bij {link}.': 'Verbs appear here once you have answered them correctly in {link}.',
  '{score} / {total} werkwoorden helemaal goed': '{score} / {total} verbs fully correct',
  '✓ Alles goed': '✓ All correct',
  'Niet helemaal — de verbeteringen staan hierboven.': 'Not quite — the corrections are shown above.',
  'Hoe werkt deze oefening?': 'How does this exercise work?',
  'Je ziet een werkwoord. Vul voor elke persoon de goede vorm in en druk op Controleer. Hoofdletters en spaties tellen niet mee, spelling wel.':
    'You see a verb. Fill in the right form for each person and press Check. Capital letters and spaces do not matter, spelling does.',
  'Werkwoorden verschijnen hier pas nadat je ze goed hebt beantwoord bij Woordenschat. In het begin is de lijst dus klein; die groeit als je meer woorden oefent.':
    'Verbs only appear here after you have answered them correctly in Vocabulary. The list is small at first and grows as you practise more words.',
  'Een scheidbaar werkwoord schrijf je als twee woorden in één vak: de persoonsvorm en het losse deel, bijvoorbeeld “bel op” voor opbellen.':
    'Write a separable verb as two words in one box: the finite verb and the loose part, for example “bel op” for opbellen.',
  'Staat er na het controleren een rood vak? Dan staat de goede vorm eronder. Met “Ik weet het niet” zie je alle vormen meteen.':
    'Is a box red after checking? The right form is shown underneath. “I don’t know” shows all forms straight away.',
  'Tegenwoordige tijd': 'Present tense',
  '{ik}: de stam van het werkwoord (infinitief zonder -en): werken → werk. Let op de spelling: maken → maak, lopen → loop.':
    '{ik}: the verb stem (the infinitive without -en): werken → werk. Watch the spelling: maken → maak, lopen → loop.',
  '{jij}, {u}, {hij}: stam + -t (werkt). Eindigt de stam al op een -t, dan komt er niets bij (hij praat, hij zit).':
    '{jij}, {u}, {hij}: stem + -t (werkt). If the stem already ends in -t, nothing is added (hij praat, hij zit).',
  '{wij}, {jullie}, {zij}: de infinitief (werken).': '{wij}, {jullie}, {zij}: the infinitive (werken).',
  'Onregelmatig: zijn (ben, bent, is, zijn), hebben (heb, hebt/heeft, hebben), kunnen, willen, zullen, mogen, gaan, staan, slaan, doen, zien.':
    'Irregular: zijn (ben, bent, is, zijn), hebben (heb, hebt/heeft, hebben), kunnen, willen, zullen, mogen, gaan, staan, slaan, doen, zien.',
  'Verleden tijd': 'Simple past',
  'Regelmatige werkwoorden: stam + -te (enkelvoud) of -ten (meervoud), of stam + -de / -den.':
    'Regular verbs: stem + -te (singular) or -ten (plural), or stem + -de / -den.',
  '’t kofschip: eindigt de stam van de infinitief (zonder -en) op {letters}? Dan -te(n), anders -de(n). Werken → werkte (stam werk), bellen → belde (stam bel), leven → leefde (stam lev).':
    '’t kofschip: does the stem of the infinitive (without -en) end in {letters}? Then -te(n), otherwise -de(n). Werken → werkte (stem werk), bellen → belde (stem bel), leven → leefde (stem lev).',
  'Sterke (onregelmatige) werkwoorden veranderen de klinker: nemen → nam, wij namen. Die moet je uit je hoofd leren.':
    'Strong (irregular) verbs change the vowel: nemen → nam, wij namen. You have to learn these by heart.',
  'In het enkelvoud is de vorm voor ik, jij, u en hij hetzelfde. Wij, jullie en zij krijgen -en (meervoud).':
    'In the singular, the form is the same for ik, jij, u and hij. Wij, jullie and zij take -en (plural).',
  'Voltooide tijd': 'Perfect tense',
  'Je maakt hem met hebben of zijn plus het voltooid deelwoord: ik heb gewerkt, ik ben gegaan.':
    'You form it with hebben or zijn plus the past participle: ik heb gewerkt, ik ben gegaan.',
  'Typ de hele vorm in één vak: “heb gewerkt”, “ben gegaan”. Hebben: heb, hebt, heeft, heeft, hebben, hebben, hebben. Zijn: ben, bent, bent, is, zijn, zijn, zijn.':
    'Type the whole form in one box: “heb gewerkt”, “ben gegaan”. Hebben: heb, hebt, heeft, heeft, hebben, hebben, hebben. Zijn: ben, bent, bent, is, zijn, zijn, zijn.',
  'Zijn gebruik je vooral bij bewegen en veranderen (gaan, komen, vallen, blijven, worden) en bij zijn zelf. Kan een werkwoord met allebei (bijvoorbeeld zwemmen), dan is elk van de twee goed.':
    'Use zijn mainly for movement and change (gaan, komen, vallen, blijven, worden) and with zijn itself. If a verb can take both (for example zwemmen), either one is accepted.',
  'Regelmatig: ge- + stam + -t of -d (gewerkt, gebeld; ’t kofschip). Sterk: ge- + stam met klinkerwisseling + -en (genomen, geslagen).':
    'Regular: ge- + stem + -t or -d (gewerkt, gebeld; ’t kofschip). Strong: ge- + stem with a vowel change + -en (genomen, geslagen).',
  'Geen ge- bij werkwoorden met be-, ge-, her-, ont- of ver- (begonnen, vergeten). Bij scheidbare werkwoorden staat ge- in het midden: opgebeld, meegenomen.':
    'No ge- on verbs starting with be-, ge-, her-, ont- or ver- (begonnen, vergeten). With separable verbs, ge- goes in the middle: opgebeld, meegenomen.',
  // separable gap-fill
  'Hoofdzin: werkwoord en partikel gescheiden': 'Main clause: verb and particle split',
  'Voltooid deelwoord': 'Past participle',
  'Aaneengeschreven vorm': 'Attached form',
  'Hoe werkt een scheidbaar werkwoord?': 'How does a separable verb work?',
  'Bij {verb} is {particle} het scheidbare deel:': 'With {verb}, {particle} is the separable part:',
  'Hoofdzin:': 'Main clause:',
  'het partikel gaat naar het einde.': 'the particle goes to the end.',
  'Bijzin:': 'Subordinate clause:',
  'het werkwoord blijft heel.': 'the verb stays in one piece.',
  'Voltooid deelwoord:': 'Past participle:',
  'komt tussen partikel en stam.': 'goes between particle and stem.',
  'Met “te”:': 'With “te”:',
  'komt ertussen.': 'goes in between.',
  Onscheidbaar: 'Inseparable',
  'zijn werkwoorden met be-, ge-, her-, ont- of ver-:': 'verbs are those starting with be-, ge-, her-, ont- or ver-:',
  'Gat {n}': 'Gap {n}',
  infinitief: 'infinitive',
  'voltooid deelwoord': 'past participle',
  // settings
  Taal: 'Language',
  'De taal van de knoppen en uitleg. De oefeningen blijven Nederlands.': 'The language of the buttons and instructions. The exercises stay Dutch.',
  Voortgang: 'Progress',
  'Je voortgang staat alleen in deze browser. Wissen zet de tellers goed/fout van die oefening terug. Als je Woordenschat wist, worden ook de vervoegingslijsten leeg, want werkwoorden ontgrendel je met je antwoorden bij Woordenschat.':
    'Your progress is stored only in this browser. Resetting clears the right/wrong counts for that exercise. If you reset Vocabulary, the conjugation lists empty too, because verbs unlock through your answers in Vocabulary.',
  'Voortgang gewist.': 'Progress reset.',
  'Ja, wissen': 'Yes, reset',
  Annuleren: 'Cancel',
  Wissen: 'Reset',
  'Voortgang geïmporteerd.': 'Progress imported.',
  'Importeren mislukt: {error}': 'Import failed: {error}',
  Alles: 'Everything',
  'Alleen veelvoorkomende woorden oefenen': 'Practise only common words',
  'Uit: ook woorden die alleen in de cursus voorkomen. Je antwoorden bij die woorden blijven bewaard.':
    'Off: also words that only occur in the course. Your answers on those words are kept.',
  'Back-up': 'Backup',
  'Voortgang exporteren': 'Export progress',
  'Voortgang importeren': 'Import progress',
  // particles
  partikel: 'particle',
  bijwoord: 'adverb',
  'geen partikel': 'not a particle',
  'Modale partikels voegen weinig toe aan de inhoud van een zin, maar veel aan de toon. Per woord staan hieronder de functies, de signalen om ze te herkennen en echte voorbeelden.':
    'Modal particles add little to the content of a sentence but a lot to its tone. Below, each word has its functions, the cues for recognising them, and real examples.',
  'Signalen:': 'Cues:',
  'automatisch gelabeld': 'auto-labeled',
  'Dit voorbeeld is automatisch gelabeld en niet door een mens nagekeken.': 'This example was labeled automatically and has not been checked by a person.',
  'Wat doet het gemarkeerde woord in deze zin?': 'What does the highlighted word do in this sentence?',
  'Welk woord past hier het best?': 'Which word fits best here?',
  'Welke versie past bij deze omschrijving?': 'Which version fits this description?',
  'Welke zin past bij deze functie?': 'Which sentence fits this function?',
  // about
  'Oefening is een kleine statische website om Nederlands te oefenen. Alles draait in je browser en je voortgang wordt lokaal op je eigen apparaat opgeslagen.':
    'Oefening is a small static website for practising Dutch. Everything runs in your browser and your progress is stored locally on your own device.',
  Gegevens: 'Data',
  'Woordenlijst: de woordenschat volgt de woordenlijst van een cursusboek Nederlands; alleen de woorden en hun de/het zijn daaruit overgenomen. Een aantal veelvoorkomende werkwoorden is zelf toegevoegd.':
    'Word list: the vocabulary follows the word list of a Dutch course book; only the words and their de/het are taken from it. A number of common verbs were added separately.',
  'Vertalingen, geslacht van zelfstandige naamwoorden en werkwoordsvervoegingen: {kaikki}-uittreksels van het {wiktionary}, onder {license}, met enkele handmatige correcties.':
    'Translations, noun genders and verb conjugations: {kaikki} extracts of {wiktionary}, under {license}, with some manual corrections.',
  'Engelse Wiktionary': 'English Wiktionary',
  'Voorbeeldzinnen: bijdragers van {tatoeba}, onder {license}; enkele uit Wiktionary.': 'Example sentences: contributors to {tatoeba}, under {license}; a few from Wiktionary.',
  'Gesprekszinnen: losse regels uit de ondertitels (TT888) van Flikken Maastricht en Flikken Rotterdam, © AVROTROS / NPO. Ze worden hier als korte citaten getoond, steeds met de aflevering erbij.':
    'Conversational sentences: single lines from the subtitles (TT888) of Flikken Maastricht and Flikken Rotterdam, © AVROTROS / NPO. They are shown here as short quotations, always with the episode they come from.',
  'Modale partikels: voorbeeldzinnen van {tatoeba} en van de door gebruikers ingezonden zinnen van {commonvoice} (CC0), met functies en toelichting in het Engels die handmatig zijn nagekeken; een paar zinnen zijn zelf geschreven.':
    'Modal particles: example sentences from {tatoeba} and from the user-submitted sentences of {commonvoice} (CC0), with functions and explanations in English that were checked by hand; a few sentences were written for this site.',
  'Uitdrukkingen: de {wikivoyage}, onder {license}, plus veelgebruikte uitdrukkingen uit de cursuswoordenlijst.':
    'Phrases: the {wikivoyage}, under {license}, plus common phrases from the course word list.',
}
