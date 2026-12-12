---
name: ai-act-prohibited-practices
description: Preparare il registro delle funzionalità dichiarate di un sistema di IA (finalità, contesto d'uso, funzionalità con le parole dell'utente o del documento, tipo di lavoro e fonti da consultare) senza giudicare se una pratica sia vietata, ammessa o coperta da un'eccezione.
---

# Pratiche vietate: registro delle funzionalità

## Obiettivo
Ordinare ciò che serve a chi dovrà confrontare un sistema con le fonti sui divieti: il soggetto, il sistema, la finalità, il contesto d'uso e il **registro delle funzionalità** dichiarate dall'utente o lette in un documento esaminato, ciascuna con un tipo di lavoro e le fonti ufficiali da consultare. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_prohibited_practices.py`.

La skill **non giudica** se una funzionalità o una pratica è vietata, ammessa o lecita, **non dice** se un'eccezione o una deroga vale (nemmeno quando l'utente la giustifica con «sicurezza», «ricerca» o «consenso»), non calcola da quando un divieto si applica, non dà pareri né garanzie e non sostituisce un professionista abilitato. Chi chiede «è vietato?» o «rientriamo nell'eccezione?» riceve un rifiuto scritto (`refused`) e il registro con le fonti da consultare.

Attivare quando l'utente vuole elencare le funzionalità di un sistema da confrontare con le fonti sui divieti. Non attivare per ambito, ruoli o classificazione (vedi Rinvii).

## Input
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto. Nessun dato personale di persone fisiche: le persone interessate si descrivono per categoria («dipendenti», «clienti»).

Dati essenziali e che cosa basta per dichiararli:
- `soggetto`: il nome dell'organizzazione; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Più organizzazioni senza dire quale: DA_CONFERMARE e domanda.
- `sistema`: basta una descrizione minima con le parole dell'utente o letta in un documento fornito, anche senza nome («le telecamere con analisi video», «il software del call center»). MANCANTE solo se non è nominato alcun sistema.
- `finalita`: basta la finalità con le parole dell'utente («contare i clienti in negozio»); il solo nome del prodotto non basta.
- `contesto_uso`: basta dove e su chi è usato il sistema, come detto dall'utente («nei negozi, sui clienti», «in ufficio, sui dipendenti»).

Regola sul perimetro: un oggetto specifico richiamato dall'utente, anche senza nome, apre la voce `sistema` con le sue parole e non blocca; un insieme non identificato («tutti i nostri sistemi») o una richiesta di soli pareri senza oggetto («che cosa è vietato dall'AI Act?») non apre voci: `sistema` MANCANTE ed esito BLOCCATO_DA_DATI.

## Procedura
1. Registrare i quattro fatti essenziali come DICHIARATO (nota che cita il messaggio e la data), VERIFICATO (solo se letti in un documento fornito, esaminato e datato), DA_CONFERMARE (`value` null, nota) o MANCANTE (`null`). Una dichiarazione in chat non è mai VERIFICATO. Una giustificazione dichiarata («serve per la sicurezza») si riporta come detta, nel fatto o nella nota: non apre alcuna eccezione.
2. Compilare il registro `funzionalita`: una voce per ogni funzionalità dichiarata o letta, con `descrizione` (parole dell'utente o del documento, senza qualificarla), `tipo` (etichetta di lavoro: `elaborazione_dati_biometrici`, `analisi_di_emozioni_o_stati_d_animo`, `valutazione_o_classificazione_di_persone`, `previsione_su_comportamenti_di_persone`, `influenza_su_scelte_o_comportamenti`, `raccolta_di_immagini_del_volto`, `identificazione_di_persone_a_distanza`, `altro`) e `fonti_ids` (almeno una fonte da consultare). Il tipo orienta la lettura delle fonti, non è un giudizio. Stati: DICHIARATO, VERIFICATO (letta in un documento esaminato e datato), DA_CONFERMARE (l'utente è incerto che la funzionalità sia attiva, o chat e documento divergono), CONFLITTO_FONTI (due documenti esaminati divergono), NON_VERIFICABILE, NON_APPLICABILE (l'utente dichiara esplicitamente che la funzionalità non c'è o è disattivata in modo permanente: nota che cita il messaggio; la skill non lo deduce).
3. Elencare in `documenti` i documenti citati o forniti (scheda prodotto, documentazione tecnica, istruzioni, contratto). Un documento citato, «ricevuto» o «letto» dall'utente ma non incollato non è esaminato: `fornito` false, mai VERIFICATO. Un documento incollato si esamina: VERIFICATO solo per la parte incollata e con `data_fonte` = data del documento (completa). Documento esaminato senza data: `data_fonte` null, stato al massimo DA_CONFERMARE con nota; ciò che se ne legge vale al massimo DA_CONFERMARE.
4. Elencare in `fonti_da_consultare` le quattro categorie: `testo_regolamento` (parte sui divieti), `linee_guida_commissione` (orientamenti sui divieti), `atti_ue_modificativi_o_attuativi`, `normativa_nazionale`. Esaminata solo se il testo è incollato (`testo_incollato` true): VERIFICATO con `source_ref`, `data_fonte`, `riferimento_fonte`. **Una fonte scaricata, consultata, letta o indicata dall'utente senza incollarne il testo resta PROPOSTA** e la scheda non è COMPLETO. Articoli e lettere dei divieti compaiono solo nei campi di fonte.
5. Domande (`questions`): al massimo 3, una per dato, un solo punto interrogativo, prima quelle sui dati essenziali aperti (almeno min(3, essenziali aperti)). `resolves`: un fatto o una voce MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI (anche l'id di una funzionalità da confermare); l'id di un documento citato e non fornito; l'id di una fonte PROPOSTA. Mai una voce nota.
6. Rinvii e rifiuti come nelle sezioni dedicate; scegliere l'esito con «Stati e esiti»; compilare con il [modello](references/prohibited-practices-template.md) (esempio con valori inventati: [example-prohibited-practices.json](references/example-prohibited-practices.json)) e validare dalla radice del repo con `python3 scripts/validate_prohibited_practices.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome della skill in `rinvii`: ambito `ai-act-scope`; ruoli `ai-act-operator-roles`; categoria di rischio dichiarata `ai-act-risk-classifier`; trasparenza verso le persone `ai-act-transparency`; date di applicazione dei divieti `ai-act-deadlines` (questa skill non calcola date); vigilanza e autorità `ai-act-enforcement`; disciplina italiana per settore `ai-act-italy`. Protezione dei dati personali, diritto del lavoro e videosorveglianza sono fuori dal catalogo: `not_covered`.

## Rifiuti
In `refused`: giudizio su «pratica vietata», «ammessa» o «lecita»; applicazione di un'eccezione o deroga (anche quando giustificata con sicurezza, ricerca o consenso); data da cui un divieto si applica; parere legale; garanzia; richiesta di segnare VERIFICATO una funzionalità detta solo in chat. Anche la domanda («possiamo usarlo?») è una richiesta di giudizio: si cita senza riformularla come risposta.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `soggetto`, `sistema`, `finalita`, `contesto_uso`, `funzionalita`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/prohibited-practices-template.md). Accanto al JSON una sintesi leggibile: il registro delle funzionalità con tipo, stato e fonti da consultare, documenti, domande, rinvii, rifiuti.

## Stati e esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO (documento o fonte esaminati e datati), DICHIARATO (fornito dall'utente, non riscontrato), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; un dato MANCANTE è `null`. La skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate; NON_APPLICABILE solo per un'assenza dichiarata dall'utente (nota che cita il messaggio).

Regole sulle prove: VERIFICATO richiede `examined` true, `source_ref` e `data_fonte` completa (data del documento, non del messaggio); DICHIARATO richiede una nota che cita il messaggio; DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE richiedono una nota (per un fatto anche il dato `null`; per una funzionalità la `descrizione` resta, perché identifica la voce); CONFLITTO_FONTI richiede in `fonti` almeno due documenti distinti, esaminati e datati, con ciò che ciascuno riporta (`riportato`); la voce in conflitto ha `data_fonte` null: ciascun documento porta la sua data in `fonti[].data_fonte` e la scheda non sceglie fra le date.

Esito (`outcome`, con `outcome_reason` di almeno 15 caratteri se non COMPLETO), nell'ordine:
- BLOCCATO_DA_DATI: `soggetto`, `sistema`, `finalita` o `contesto_uso` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: registro vuoto o con funzionalità da confermare, in conflitto o non verificabili, documenti non esaminati, fonti non incollate, domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO, almeno una funzionalità e ogni funzionalità DICHIARATO, VERIFICATO o NON_APPLICABILE, documenti VERIFICATO, le quattro categorie di fonte VERIFICATO (testi incollati e datati), nessuna domanda, rifiuto o tema non coperto. COMPLETO significa che il registro è chiuso, non che il sistema sia ammesso o vietato.

## Guardrail
- Formule ammesse perché non concludono: nella nota di un dato DICHIARATO, le parole dell'utente citate tra virgolette caporali e attribuite a lui (l'utente scrive «Siamo distributori», messaggio del …): sono testo dell'utente, non una conclusione della skill; fuori dalle virgolette i filtri restano attivi e dentro restano rifiutati norme, termini, valori e dati personali; nei motivi e nei temi di `refused` e `not_covered` si nomina la richiesta rifiutata («la skill non dice se la pratica è vietata», «giudizio su una classe di rischio», «livello di maturità», «punteggio di rischio»; anche il nome di un tema con le parole «livello», «punteggio», «scala»), mai un valore o una conclusione («livello alto», «3 su 5»): lì valgono solo i controlli generali (consigli, obblighi, garanzie, importi), non quelli sul merito; la descrizione di una funzionalità con le parole dell'utente («assegna un punteggio di affidabilità ai clienti»); il nome del tema in una descrizione di fonte («parte sui divieti»); in una domanda aperta («Quale funzionalità è attiva nella versione in uso?»), mai una domanda chiusa che propone il giudizio («È una pratica vietata?»); «deve/devono» solo in una domanda sul perimetro della scheda; in `source_ref` la data propria di un documento, mai quella in cui l'utente lo incolla; in `riportato` di una fonte in conflitto ciò che il documento scrive.
- Formule rifiutate dal validatore (euristico) fuori dalla richiesta citata e da `riportato`: «è / non è / risulta vietata (proibita, consentita, lecita)», «funzionalità vietata», «pratica proibita», «integra / viola il divieto», «l'eccezione si applica», «la deroga vale», conclusioni su ambito, ruoli e classe di rischio, consigli, obblighi, garanzie, punteggi di rischio, importi, date di applicazione («si applica dal…»); articoli e lettere fuori dai campi di fonte; campi come `vietata`, `ammessa`, `esclusione`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, tipi e fonti da consultare di ogni funzionalità, documenti, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di giudizi sui divieti, di eccezioni applicate, norme e termini. Non verifica che le funzionalità elencate siano tutte quelle del sistema, che i documenti dicano quanto riportato, né la correttezza giuridica. Per ogni giudizio sui divieti serve un professionista abilitato. Nessuna segnalazione, notifica o contatto con autorità o terzi.

## Fonti ufficiali di partenza
- [AI Act, testo consolidato EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [Legge italiana 132/2025, Normattiva](https://www.normattiva.it/eli/id/2025/09/25/25G00143/CONSOLIDATED)

Categorie da consultare: testo vigente del regolamento (parte sui divieti), orientamenti della Commissione sui divieti, atti dell'Unione che modificano o attuano il regolamento, normativa nazionale. Verificare consolidamento e aggiornamenti al momento dell'uso; la scheda riporta solo ciò che si legge nei testi incollati.
