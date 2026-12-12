---
name: ai-act-enforcement
description: Compilare una scheda di lavoro su vigilanza, autorità competenti, canali di segnalazione e comunicazione, documentazione da preparare e categorie di sanzioni dell'AI Act, con fonti e stati, senza quantificare sanzioni né accertare violazioni.
---

# Vigilanza, autorità e sanzioni

## Competenza e criterio di attivazione
Dato un soggetto con un ruolo dichiarato, uno Stato membro (o l'Italia), un settore e un evento che apre il caso (richiesta di un'autorità, segnalazione, oppure nessun evento), produrre una **scheda di lavoro** che elenca: le categorie di autorità da considerare, i canali di segnalazione e comunicazione, che cosa documentare in caso di richiesta o ispezione, le categorie di sanzioni e i fattori da cercare nelle fonti. Per ogni voce indica la **categoria di fonte ufficiale da consultare** e lo stato.

Attivare quando l'utente chiede chi vigila, quali autorità entrano nel caso, come rispondere a una richiesta dell'autorità, cosa conservare in vista di un'ispezione, o quali categorie di sanzioni e fattori esistono. Non attivare per incidenti gravi o monitoraggio post-commercializzazione (vedi Rinvii).

La skill **non dà pareri**, **non garantisce esiti di ispezioni**, **non quantifica sanzioni**, **non dice se esiste una violazione né se un comportamento è conforme**, e non determina da sola quale autorità sia competente: propone categorie e fonti da consultare. Rifiuta per iscritto le richieste di questo tipo (punto 7).

## Rinvii e sovrapposizioni
- [`ai-act-italy`](../ai-act-italy/SKILL.md) mappa gli articoli della legge italiana per settore e gli atti attuativi; **non copre le autorità**. Per un caso italiano, la designazione delle autorità si cerca negli atti nazionali (fonte da consultare qui), mentre la mappa per settore resta a `ai-act-italy`.
- [`ai-act-monitoring-incidents`](../ai-act-monitoring-incidents/SKILL.md) tratta sorveglianza post-commercializzazione, registrazione degli eventi e incidenti gravi con le relative comunicazioni. Qui non si valuta se un evento è un incidente grave né quali obblighi di comunicazione ne derivano: si rinvia a quella skill e, per i soli canali da individuare, si riporta il canale come voce `NON_VERIFICABILE` o `DA_CONFERMARE`.
- [`ai-act-operator-roles`](../ai-act-operator-roles/SKILL.md) qualifica i ruoli; qui il ruolo è **dichiarato** dal soggetto e mai dedotto. [`ai-act-deadlines`](../ai-act-deadlines/SKILL.md) tratta il calendario di applicazione; i termini di risposta a una richiesta non si ricavano a memoria: si leggono nella richiesta.
- Protezione dei dati personali, whistleblowing generale e responsabilità civile sono fuori dal catalogo: rinvio come solo testo nella scheda.
- Le skill del repo restano autonome: questa non dipende da altre e non richiede l'orchestratore.

## Input necessari
Quattro dati minimi, ciascuno con uno stato:
1. **Ruolo del soggetto**: `fornitore`, `deployer` o `altro` (descritto nella nota), **dichiarato** dal soggetto. Non si deduce dal prodotto, dal nome commerciale o dal settore.
2. **Giurisdizione**: `italia` oppure `altro_stato_membro` (con `member_state` indicato dal soggetto).
3. **Settore** in cui il sistema è usato.
4. **Evento che apre il caso**: `richiesta_autorita`, `segnalazione` oppure `nessuno` (scheda preventiva). Con una richiesta dell'autorità servono il documento della richiesta (fornito o solo citato) e, se noto, il termine di risposta riportato dalla richiesta.

Se manca uno di questi dati, fermarsi con `BLOCCATO_DA_DATI` e fare al massimo 3 domande, una per dato mancante, in quest'ordine di priorità: ruolo, giurisdizione, evento che apre il caso, settore. Se mancano tutti e quattro, le domande vanno sui primi tre e il settore si nomina in `outcome_reason`. Ciò che l'utente riferisce di un terzo («il fornitore ci ha detto», «l'autorità ci ha detto al telefono») è `DICHIARATO`, con nota che indica la provenienza dal terzo e `reference` con messaggio e data, mai `VERIFICATO` senza una fonte esaminata; `DA_CONFERMARE` solo se l'utente stesso è incerto. Non presumere nulla: «siamo a Roma» non dice il ruolo; «siamo un ospedale» non dice la giurisdizione dell'autorità oltre quanto dichiarato.

## Metodo
1. Registrare i quattro dati minimi con il loro stato: una dichiarazione dell'utente in chat è `DICHIARATO` con messaggio e data in `reference`, mai `VERIFICATO`. Un dato non fornito è `null` con stato `MANCANTE`, mai un segnaposto né un valore inventato.
2. Se l'evento è una richiesta dell'autorità: registrare il documento (`request_document`), se è stato fornito e se è stato esaminato. Un documento citato ma non fornito resta non esaminato; il termine di risposta è `MANCANTE` finché non si legge nella richiesta.
3. Elencare le fonti consultabili (`sources`) per categoria: testo del regolamento, atti nazionali, atti dell'autorità, linee guida, provvedimenti, documenti del soggetto. Una fonte conta solo se **esaminata** e datata; una fonte citata ma non letta ha `examined` false. Non citare articoli, norme, termini o importi a memoria: gli estremi puntuali si scrivono solo nei campi della fonte esaminata (`title`, `version_or_date`, `locator`). Date di una fonte: `version_or_date` è la data di versione indicata nel testo (per un testo consolidato, quella del consolidamento), `null` se il testo non ne indica una; `consulted_on` è la data di consultazione dichiarata dall'utente o di esame del testo incollato, mai la data del messaggio.
4. Compilare le **autorità** per categoria (vigilanza del mercato, autorità notificante, ufficio europeo per l'IA, protezione dei dati, autorità settoriali, tutela dei diritti fondamentali). Tutte le categorie compaiono: una non pertinente è `NON_APPLICABILE` con il motivo. Il nome di un'autorità è `VERIFICATO` solo se una fonte esaminata la designa; altrimenti `DA_CONFERMARE` o `MANCANTE`, e la scheda indica la fonte da consultare.
5. Compilare i **canali** di segnalazione e comunicazione (risposta a richiesta, segnalazione ricevuta o da effettuare, canale interno, reclamo o ricorso) con la fonte che li indica. La skill non invia nulla. Se la segnalazione riguarda un possibile incidente grave, rinvio a `ai-act-monitoring-incidents`.
6. Compilare la **documentazione** da conservare o preparare (tecnica, registri e log, ruoli e responsabilità, comunicazioni con le autorità, decisioni, misure correttive): `PROPOSTA` se è solo un elemento da raccogliere, `DICHIARATO` se il soggetto dice che esiste (con riferimento), `VERIFICATO` solo con un documento del soggetto esaminato e datato. Si propone di raccogliere ciò che serve a documentare il caso; non si valuta se la documentazione basta.
7. Compilare le **categorie di sanzioni** e i **fattori da considerare** come voci da estrarre dalle fonti ufficiali: etichette di categoria e di gruppo di fattori, senza importi, percentuali, massimali, stime o probabilità. Le etichette dei gruppi di fattori sono di lavoro, non l'elenco normativo: l'elenco si legge nella fonte.
8. Rifiutare per iscritto, in `refusals`, le richieste di: parere legale, quantificazione di sanzioni, accertamento di una violazione o di conformità, garanzia sull'esito di un'ispezione, invio di comunicazioni all'autorità. Anche un rifiuto implicito in forma di domanda («rischiamo una multa?», «siamo a posto?») è una richiesta di parere: si cita senza riformularla come conclusione.
9. Determinare l'esito con le regole sotto, compilare la scheda seguendo il [modello](references/enforcement-template.md) e validarla con `python3 scripts/validate_enforcement_sheet.py scheda.json`, lanciato **dalla radice del repo** (la cartella che contiene `ai-act-enforcement/` e `scripts/`); i file richiamati in questa skill hanno percorsi relativi alla cartella della skill. Confrontare il comportamento con i [casi di prova](references/test-cases.md).

## Output atteso
Una scheda di lavoro in JSON conforme al [modello](references/enforcement-template.md) (vedi l'[esempio valido](references/example-sheet.json)), con una sintesi leggibile: i quattro dati minimi con stato, le autorità per categoria con la fonte da consultare, i canali, la documentazione proposta, le categorie di sanzioni e i fattori da cercare, domande aperte (massimo 3), rinvii e rifiuti. La scheda non contiene conclusioni sul merito, né importi, né norme citate a memoria.

## Stati e esiti
Ogni voce porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO (fonte primaria o documento esaminato e datato), DICHIARATO (fornito dal richiedente, non riscontrato), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza e un dato MANCANTE non vale zero.

Regole del validatore sugli stati:
- `VERIFICATO`: serve almeno una fonte con `examined` true e data di consultazione; per le voci normative non basta un documento del soggetto. Una dichiarazione in chat non è mai `VERIFICATO`.
- `DICHIARATO`: richiede `reference` con messaggio e data (AAAA-MM-GG). Nella `note` le parole dell'utente si citano tra virgolette caporali, attribuite a lui (l'utente scrive «l'autorità è quella del ministero»): sono testo dell'utente, non una conclusione della scheda; fuori dalle virgolette il filtro sulle conclusioni resta attivo e dentro restano rifiutati importi, norme e termini.
- `CONFLITTO_FONTI`: almeno due fonti documentali distinte e esaminate, `value` null, nota sul punto di divergenza.
- `MANCANTE`, `NON_VERIFICABILE`, `NON_APPLICABILE`: `value` null; `NON_APPLICABILE`, `NON_VERIFICABILE`, `DA_CONFERMARE` e `IPOTESI` richiedono una nota con il motivo. Il ruolo non ammette `IPOTESI` o `PROPOSTA`.

**Come scegliere l'esito** (il validatore lo determina e lo confronta con quello dichiarato):
- `BLOCCATO_DA_DATI`: manca almeno uno dei quattro dati minimi (valore null). Domande: massimo 3, una per dato mancante. Nella scheda bloccata le fonti da consultare si elencano comunque (almeno il testo del regolamento, `examined` false se non incollato); le sezioni di lavoro restano vuote salvo le voci che l'utente ha già dichiarato o che si leggono in una fonte esaminata (nessuna voce `MANCANTE` o `PROPOSTA` aperta dalla skill).
- `BLOCCATO_DA_FONTI`: i dati minimi ci sono ma nessuna fonte è stata esaminata e datata (per esempio il documento della richiesta e gli atti nazionali sono solo citati).
- `PARZIALE`: dati minimi presenti e almeno una fonte esaminata, ma resta almeno una voce bloccante (`MANCANTE`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI`), una fonte non esaminata, oppure la richiesta dell'autorità non è stata esaminata.
- `COMPLETO`: dati minimi presenti, tutte le fonti elencate esaminate e datate, nessuna voce bloccante, richiesta dell'autorità esaminata se è l'evento. Incompatibile con ruolo, giurisdizione, settore o evento ignoti. `outcome_reason` è `null`.
`outcome_reason` è obbligatorio se l'esito non è COMPLETO. L'esito riguarda la scheda, non il merito: `COMPLETO` non significa che il soggetto sia in regola.

## Chiavi JSON essenziali
Scheda: `schema_version` (1), `request_summary`, `subject_role`, `jurisdiction`, `member_state`, `sector`, `trigger_event`, `request_document`, `response_deadline`, `sources`, `authorities`, `channels`, `documentation`, `sanction_categories`, `sanction_factors`, `questions`, `referrals`, `refusals`, `outcome`, `outcome_reason`. Ogni voce di lavoro ha `value`, `status`, `source_ids`, `reference`, `note`, più la chiave di classificazione (`category`, `kind`, `label` o `group`). Una fonte ha `id` (F1...), `kind`, `title`, `url`, `version_or_date`, `consulted_on`, `examined`, `locator`. Il dettaglio è nel [modello](references/enforcement-template.md).

Segnaposto: il validatore rifiuta il valore intero di un campo di testo se è vuoto o uno fra «n.d.», «n/a», «non indicato», «da definire», «tbd», «ignoto», «unknown», «-» e simili. Dove l'utente non fornisce un dato, usare `null` con stato `MANCANTE`, mai un segnaposto né 0.

## Limiti e sicurezza
Non dare pareri, non garantire esiti, non quantificare sanzioni, non accertare violazioni né conformità, non indicare l'autorità competente come conclusione. Non citare norme, articoli, importi, termini o date a memoria: indicare la categoria di fonte (testo del regolamento, atti dell'autorità, linee guida, provvedimenti) e riportare gli estremi solo dalle fonti esaminate. Non trasmettere comunicazioni, risposte o segnalazioni ad autorità e non modificare sistemi o registri senza autorizzazione. Il validatore controlla forma, stati, tracciabilità e coerenza dell'esito, non che le fonti dicano ciò che la scheda riporta né che le autorità indicate siano quelle competenti; i controlli su importi, articoli, termini e frasi di conclusione sono euristici. Evitare dati personali non necessari. Per ogni conclusione giuridica, rivolgersi a un professionista abilitato.

## Fonti ufficiali di partenza
- [AI Act, testo consolidato EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [Legge italiana 132/2025, Normattiva](https://www.normattiva.it/eli/id/2025/09/25/25G00143/CONSOLIDATED)

Categorie da consultare: testo del regolamento (capi su governance, vigilanza e sanzioni), atti nazionali di designazione delle autorità, atti e comunicazioni delle autorità, linee guida, provvedimenti. Le URL sono punti di partenza: verificare consolidamento, aggiornamenti e decorrenza al momento dell'uso.
