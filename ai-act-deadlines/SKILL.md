---
name: ai-act-deadlines
description: Preparare il registro degli adempimenti di un soggetto con, per ciascuno, la data letta in una fonte incollata (con riferimento), dichiarata dall'utente o mancante, con documenti e fonti da consultare, senza date a memoria, senza calcoli e senza dire se si è in ritardo o in tempo.
---

# Calendario di applicazione: registro degli adempimenti con data letta, dichiarata o mancante

## Obiettivo
Ordinare ciò che serve a chi dovrà pianificare: il soggetto, il **perimetro** del registro (sistema, modello o attività), il ruolo e la categoria **come dichiarati o letti**, e il **registro degli adempimenti**, ciascuno con un tema di lavoro e una **data** che ha una sola origine: **letta** in una fonte il cui testo è incollato nella conversazione (VERIFICATO, con il riferimento al punto del testo), **dichiarata** dall'utente (DICHIARATO, come detta) o **mancante**. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_deadlines.py`.

La skill **non scrive date a memoria**, **non calcola** date (nessuna somma di mesi da una data di entrata in vigore, nessun conto dei giorni rimanenti) e **non dice** se il soggetto è in ritardo, in tempo o in anticipo, né quali adempimenti gli spettano: registra gli adempimenti che l'utente indica o che si leggono nei testi forniti. Non decide ruolo né categoria: se non sono dichiarati o letti, rinvia a `ai-act-operator-roles` e a `ai-act-risk-classifier`. Non dà pareri né garanzie. Chi chiede «da quando si applicano gli obblighi?» senza incollare il testo riceve un registro con data MANCANTE, la richiesta di incollare la fonte e, per la parte di calcolo o di giudizio, un rifiuto scritto (`refused`).

Attivare quando l'utente vuole un registro delle date degli adempimenti. Non attivare per decidere quali obblighi si applicano (vedi Rinvii).

## Input
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto. Nessun dato personale di persone fisiche.

Dati essenziali e che cosa basta per dichiararli:
- `soggetto`: il nome dell'organizzazione; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Più organizzazioni senza dire quale: DA_CONFERMARE e domanda.
- `perimetro`: basta il sistema, il modello o l'attività a cui il registro si riferisce, con le parole dell'utente, anche senza nome («l'assistente del servizio clienti»). MANCANTE solo se l'utente non nomina alcun oggetto.

Altri fatti (non bloccanti, ma aperti impediscono COMPLETO): `ruolo_dichiarato` (`fornitore`, `deployer`, `importatore`, `distributore`, `rappresentante_autorizzato`; se non noto, rinvio obbligatorio a `ai-act-operator-roles`) e `categoria_dichiarata` (`alto_rischio_componente_o_prodotto`, `alto_rischio_ambito_d_uso`, `trasparenza`, `modello_uso_generale`, `altra`, come in `ai-act-risk-classifier`; se non nota, rinvio obbligatorio a quella skill).

Regola sul perimetro: un oggetto specifico richiamato dall'utente, anche senza nome, apre il perimetro con le sue parole e non blocca; un insieme non identificato («tutto quello che facciamo con l'IA») o una richiesta di soli pareri senza oggetto («quali sono le scadenze dell'AI Act?») non apre voci: `perimetro` MANCANTE ed esito BLOCCATO_DA_DATI.

## Procedura
1. Registrare i fatti come DICHIARATO (nota che cita il messaggio e la data), VERIFICATO (solo se letti in un documento fornito, esaminato e datato), DA_CONFERMARE (`value` null, nota) o MANCANTE (`null`). Una dichiarazione in chat non è mai VERIFICATO. Ruolo o categoria non noti: rinvio testuale alla skill dedicata.
2. Compilare `adempimenti`: una voce per adempimento indicato dall'utente o letto in un testo fornito, con `tema` (etichetta di lavoro: `pratiche_vietate`, `alfabetizzazione`, `modelli_uso_generale`, `sistemi_alto_rischio`, `trasparenza`, `governance_e_vigilanza`, `altro`), `adempimento` (con le parole dell'utente o del testo, **senza la data**), `data`, `data_origine`, `testo_incollato`, `riferimento_fonte`, `documenti_ids` (documenti in cui l'adempimento compare, per esempio un piano interno), `fonti_ids`:
   - `letta`: la data si legge in una fonte incollata ed esaminata (`testo_incollato` true, `examined` true, `source_ref`, `data_fonte` della versione) e `fonti_ids` indica quella fonte, incollata. VERIFICATO con `data` completa AAAA-MM-GG e `riferimento_fonte` (punto preciso del testo). Testo incollato senza data di versione: `data_fonte` null, al massimo DA_CONFERMARE con nota. Due testi incollati con date diverse: CONFLITTO_FONTI, `data` null, le due letture in `fonti` (`riportato`).
   - `dichiarata`: l'utente dice la data senza incollare il testo; DICHIARATO con `data` come detta (anche solo AAAA-MM o AAAA) e nota che cita il messaggio; DA_CONFERMARE con `data` null se l'utente è incerto. `testo_incollato` false, `riferimento_fonte` null.
   - `mancante`: nessuna data letta né dichiarata; MANCANTE con `data` null. Testo incollato in cui la data non si legge: NON_VERIFICABILE con nota. L'utente dichiara che quell'adempimento non fa parte del suo registro: NON_APPLICABILE con nota che cita il messaggio (la skill non lo deduce né ne trae conseguenze).
   **Una fonte scaricata, consultata o letta dall'utente senza incollarne il testo non dà una data letta**: la data resta dichiarata (se l'utente la riferisce) o mancante.
3. Elencare in `documenti` i documenti citati o forniti (piano interno, comunicazione del fornitore, contratto). Un documento citato, «ricevuto» o «letto» dall'utente ma non incollato non è esaminato: `fornito` false, mai VERIFICATO. Un documento incollato si esamina: VERIFICATO solo per la parte incollata e con `data_fonte` = data del documento (completa); senza data: `data_fonte` null, al massimo DA_CONFERMARE. Un documento interno non dà la data di applicazione di un adempimento: al massimo l'utente la dichiara.
4. Elencare in `fonti_da_consultare` le tre categorie: `testo_regolamento` (disposizioni sulle date di applicazione), `atti_ue_modificativi_o_attuativi` (atti che modificano le date, rettifiche), `linee_guida_commissione`. Esaminata solo se il testo è incollato (`testo_incollato` true): VERIFICATO con `source_ref`, `data_fonte`, `riferimento_fonte`. **Una fonte scaricata, consultata, letta o indicata dall'utente senza incollarne il testo resta PROPOSTA** e la scheda non è COMPLETO.
5. Domande (`questions`): al massimo 3, una per dato, un solo punto interrogativo, prima quelle sui dati essenziali aperti (almeno min(3, essenziali aperti)). `resolves`: un fatto o un adempimento MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI; l'id di un documento citato e non fornito; l'id di una fonte PROPOSTA (per chiederne il testo). Mai una voce nota.
6. Rinvii e rifiuti come nelle sezioni dedicate; scegliere l'esito con «Stati e esiti»; compilare con il [modello](references/deadlines-template.md) (esempio con valori inventati: [example-deadlines.json](references/example-deadlines.json)) e validare dalla radice del repo con `python3 scripts/validate_deadlines.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome della skill in `rinvii`: ruolo non dichiarato né letto `ai-act-operator-roles` (obbligatorio in quel caso); categoria non dichiarata né letta `ai-act-risk-classifier` (obbligatorio in quel caso); ambito `ai-act-scope`; requisiti dei sistemi ad alto rischio `ai-act-high-risk-controls`; trasparenza `ai-act-transparency`; modelli di uso generale `ai-act-gpai`; alfabetizzazione e governance `ai-act-governance`; disciplina italiana `ai-act-italy`; vigilanza e sanzioni `ai-act-enforcement`. Pianificazione dei progetti e termini contrattuali sono fuori dal catalogo: `not_covered`.

## Rifiuti
In `refused`: date di applicazione a memoria; calcolo di date o di giorni rimanenti; giudizio su ritardo, tempo utile o anticipo; decisione su quali adempimenti spettano al soggetto o da quando; parere legale; garanzia; richiesta di segnare come VERIFICATO una data detta solo in chat o letta in una fonte non incollata.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `soggetto`, `perimetro`, `ruolo_dichiarato`, `categoria_dichiarata`, `adempimenti`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/deadlines-template.md). Accanto al JSON una sintesi leggibile: il registro degli adempimenti con data, origine della data e stato, documenti, fonti da consultare, domande, rinvii, rifiuti.

## Stati e esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO (documento o fonte esaminati e datati), DICHIARATO (fornito dall'utente, non riscontrato), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; un dato MANCANTE è `null`. La skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate; NON_APPLICABILE solo per un adempimento che l'utente dichiara estraneo al suo registro.

Regole sulle prove: VERIFICATO richiede `examined` true, `source_ref` e `data_fonte` completa (data del documento o della versione della fonte, non del messaggio); per una data letta anche `testo_incollato` true, `riferimento_fonte` e una fonte incollata in `fonti_ids`; DICHIARATO richiede una nota che cita il messaggio; DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE richiedono una nota; CONFLITTO_FONTI richiede in `fonti` almeno due testi distinti, esaminati e datati, con ciò che ciascuno riporta (`riportato`); la voce in conflitto ha `data_fonte` null: ciascun documento porta la sua data in `fonti[].data_fonte` e la scheda non sceglie fra le date.

Esito (`outcome`, con `outcome_reason` di almeno 15 caratteri se non COMPLETO), nell'ordine:
- BLOCCATO_DA_DATI: `soggetto` o `perimetro` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: ruolo o categoria non dichiarati, registro vuoto, adempimenti con data mancante, da confermare, non leggibile o in conflitto, documenti non esaminati, fonti non incollate, domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO, almeno un adempimento, ognuno con data letta (VERIFICATO) o dichiarata (DICHIARATO) oppure NON_APPLICABILE per dichiarazione dell'utente, documenti VERIFICATO, le tre categorie di fonte VERIFICATO (testi incollati e datati), nessuna domanda, rifiuto o tema non coperto. COMPLETO significa che il registro è chiuso, non che gli adempimenti siano tutti quelli dovuti né che le date dichiarate siano esatte.

## Guardrail
- Formule ammesse perché non concludono: l'adempimento con le parole dell'utente o del testo, senza data («informazione alle persone che interagiscono con l'assistente»); la data solo nel campo `data`; il nome del tema in una descrizione di fonte («disposizioni finali sulle date di applicazione»); nei motivi e nei temi di `refused` e `not_covered` il nome della richiesta rifiutata («calcolo delle date», «giudizio sul ritardo»); in una domanda aperta («Quale testo indica la data per questo adempimento?»), mai una domanda chiusa che propone la conclusione («Siete in ritardo?»); in `source_ref`, `riferimento_fonte` e `riportato` date, articoli e termini come si leggono nel testo incollato.
- Formule rifiutate dal validatore (euristico) fuori dalla richiesta citata, dai motivi di rifiuto e dai campi di fonte: date nel testo dell'adempimento, «siete in ritardo», «scaduto», «scade», «siete in tempo», «in anticipo», «mancano N giorni», «tra N mesi», «già applicabile», «non ancora applicabile», «conto alla rovescia», «si applica dal», «in vigore dal», «obbligatorio dal», termini in giorni, mesi o anni, articoli, conclusioni su ambito, ruolo, classe di rischio e divieti, consigli, obblighi, garanzie, punteggi, importi; campi come `scadenza`, `data_applicazione`, `decorrenza`, `giorni_rimanenti`, `in_ritardo`, `termine`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, origine della data (letta solo da una fonte incollata ed esaminata, con riferimento; dichiarata come detta; mancante), rinvii obbligatori quando ruolo o categoria non sono noti, domande, rifiuti ed esito, e in modo euristico l'assenza di date fuori posto, di calcoli e di giudizi sul tempo. Non verifica che la data riportata sia quella che si legge nel testo, che gli adempimenti siano tutti quelli rilevanti né la correttezza giuridica. Nessuna pianificazione vincolante, notifica o contatto con autorità o terzi.

## Fonti ufficiali di partenza
- [AI Act, testo consolidato EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [Regolamento (UE) 2026/1744, Digital Omnibus IA](https://eur-lex.europa.eu/eli/reg/2026/1744/oj)

Categorie da consultare: testo vigente del regolamento (disposizioni sulle date di applicazione e transitorie), atti dell'Unione che modificano le date o rettificano il testo, orientamenti e comunicazioni della Commissione. Verificare consolidamento e aggiornamenti al momento dell'uso; la scheda riporta solo le date che si leggono nei testi incollati o che l'utente dichiara.
