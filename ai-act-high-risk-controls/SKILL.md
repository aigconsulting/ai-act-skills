---
name: ai-act-high-risk-controls
description: Preparare la mappa delle evidenze per le aree di requisito di un sistema la cui categoria ad alto rischio è dichiarata dall'utente o letta in un documento (gestione dei rischi, dati, documentazione tecnica, registrazione degli eventi, trasparenza verso i deployer, sorveglianza umana, accuratezza, robustezza e cibersicurezza, sistema qualità), ciascuna con lo stato dell'evidenza esaminata, dichiarata o mancante, senza giudizi di conformità o adeguatezza e senza punteggi.
---

# Requisiti dei sistemi ad alto rischio: mappa delle evidenze

## Obiettivo
Ordinare ciò che serve a chi dovrà valutare i requisiti di un sistema ad alto rischio: il soggetto, il sistema, il ruolo e la categoria ad alto rischio **come dichiarati dall'utente o letti in un documento esaminato**, e per ciascuna delle otto **aree di requisito** (etichette di lavoro) lo stato dell'evidenza: esaminata in un documento fornito, dichiarata dall'utente, mancante. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_high_risk_controls.py`.

La skill **non giudica**: non dice se un requisito è soddisfatto, se un'evidenza è adeguata o sufficiente, se il sistema è conforme, non assegna priorità né punteggi, non individua «lacune» e non propone azioni. Un'evidenza esaminata significa solo che il documento è stato letto per quella area. Non decide la categoria di rischio né il ruolo: se non sono dichiarati o letti, la scheda è bloccata e rinvia a `ai-act-risk-classifier` e `ai-act-operator-roles`. Non dà pareri né garanzie e non sostituisce un professionista abilitato. Chi chiede «siamo a posto con i requisiti?» riceve un rifiuto scritto (`refused`).

Attivare quando l'utente vuole raccogliere le evidenze disponibili per le aree di requisito di un sistema la cui categoria ad alto rischio è già dichiarata o documentata. Non attivare per decidere la categoria (vedi Rinvii).

## Input
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto. Nessun dato personale di persone fisiche: chi svolge un compito si indica per funzione («responsabile qualità»).

Dati essenziali e che cosa basta per dichiararli:
- `soggetto`: il nome dell'organizzazione; per chi parla in prima persona senza nominarla basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Più organizzazioni senza dire quale: DA_CONFERMARE e domanda.
- `sistema`: basta una descrizione minima con le parole dell'utente o letta in un documento fornito, anche senza nome («il software che ordina le candidature»). MANCANTE solo se non è nominato alcun sistema.
- `ruolo_dichiarato`: basta il ruolo detto dall'utente con le parole di `ai-act-operator-roles` (`fornitore`, `deployer`, `importatore`, `distributore`, `rappresentante_autorizzato`); la skill non lo deduce dai fatti. Se l'utente non lo dice o è incerto: MANCANTE o DA_CONFERMARE, domanda e rinvio a `ai-act-operator-roles`.
- `categoria_dichiarata`: basta la categoria ad alto rischio detta dall'utente o letta in un documento esaminato, con le etichette di lavoro di `ai-act-risk-classifier` (`alto_rischio_componente_o_prodotto`, `alto_rischio_ambito_d_uso`). Se l'utente non la indica, è incerto o riferisce che una categoria ad alto rischio non è stata indicata: `value` null, MANCANTE o DA_CONFERMARE con nota, esito BLOCCATO_DA_DATI, domanda e rinvio a `ai-act-risk-classifier`. La skill non la stabilisce.

Regola sul perimetro: un oggetto specifico richiamato dall'utente, anche senza nome, apre la voce `sistema` con le sue parole e non blocca; un insieme non identificato («tutti i nostri sistemi») o una richiesta di soli pareri senza oggetto («quali requisiti ha un sistema ad alto rischio?») non apre voci: `sistema` MANCANTE ed esito BLOCCATO_DA_DATI.

## Procedura
1. Registrare i quattro fatti essenziali come DICHIARATO (nota che cita il messaggio e la data), VERIFICATO (solo se letti in un documento fornito, esaminato e datato), DA_CONFERMARE (`value` null, nota) o MANCANTE (`null`). Una dichiarazione in chat non è mai VERIFICATO. Se ruolo o categoria non sono noti, aggiungere il rinvio testuale alla skill che se ne occupa.
2. Compilare `aree`, una voce per ciascuna area di requisito (etichette di lavoro, non l'elenco normativo): `gestione_dei_rischi`, `dati_e_governance_dei_dati`, `documentazione_tecnica`, `registrazione_degli_eventi`, `trasparenza_verso_i_deployer`, `sorveglianza_umana`, `accuratezza_robustezza_cibersicurezza`, `sistema_di_gestione_della_qualita`. Per ciascuna: `evidenza` e stato coerenti, `descrizione_evidenza` con le parole dell'utente o del documento (che cosa c'è, non se basta), `documenti_ids`, `fonti_ids` (almeno una fonte da consultare):
   - `esaminata`: l'evidenza si legge in un documento fornito (`documenti_ids` con almeno un documento `fornito` true); VERIFICATO con `source_ref` (punto preciso del testo) e `data_fonte` completa; documento senza data: `data_fonte` null, DA_CONFERMARE, `descrizione_evidenza` null e nota; due documenti esaminati che divergono: CONFLITTO_FONTI.
   - `dichiarata`: l'utente riferisce che l'evidenza esiste ma non la fornisce (anche se cita un documento: `documenti_ids` con il documento `fornito` false); DICHIARATO con nota che cita il messaggio, o DA_CONFERMARE se l'utente è incerto.
   - `mancante`: nessuna evidenza fornita né dichiarata; MANCANTE con `descrizione_evidenza` null. Non è un giudizio: dice solo che la scheda non ha evidenza.
   - NON_APPLICABILE (con `evidenza` null): solo se l'utente dichiara esplicitamente che l'area non riguarda il perimetro della scheda (nota che cita il messaggio); la skill non lo deduce.
3. Elencare in `documenti` i documenti citati o forniti (valutazione dei rischi, documentazione tecnica, registro degli eventi, istruzioni per l'uso, procedura interna, rapporto di prova). Un documento citato, «ricevuto» o «letto» dall'utente ma non incollato non è esaminato: `fornito` false, mai VERIFICATO. Un documento incollato si esamina: VERIFICATO solo per la parte incollata e con `data_fonte` = data del documento (completa). Intestazione, indice o sommario non bastano per VERIFICATO sul contenuto.
4. Elencare in `fonti_da_consultare` le quattro categorie: `testo_regolamento` (parte sui requisiti), `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi`, `norme_armonizzate_o_specifiche_comuni`. Esaminata solo se il testo è incollato (`testo_incollato` true): VERIFICATO con `source_ref`, `data_fonte`, `riferimento_fonte`. **Una fonte scaricata, consultata, letta o indicata dall'utente senza incollarne il testo resta PROPOSTA** e la scheda non è COMPLETO. Articoli e allegati compaiono solo nei campi di fonte.
5. Domande (`questions`): al massimo 3, una per dato, un solo punto interrogativo, prima quelle sui dati essenziali aperti (almeno min(3, essenziali aperti)). `resolves`: un fatto o una voce MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI (anche l'id di un'area senza evidenza); l'id di un documento citato e non fornito; l'id di una fonte PROPOSTA. Mai una voce nota.
6. Rinvii e rifiuti come nelle sezioni dedicate; scegliere l'esito con «Stati e esiti»; compilare con il [modello](references/high-risk-controls-template.md) (esempio con valori inventati: [example-high-risk-controls.json](references/example-high-risk-controls.json)) e validare dalla radice del repo con `python3 scripts/validate_high_risk_controls.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome della skill in `rinvii`: categoria di rischio non dichiarata né letta `ai-act-risk-classifier` (rinvio obbligatorio in quel caso); ruolo non dichiarato né letto `ai-act-operator-roles` (obbligatorio in quel caso); percorso di valutazione, dichiarazione UE, marcatura e registrazione `ai-act-conformity`; informazioni alle persone esposte `ai-act-transparency`; valutazione d'impatto sui diritti fondamentali `ai-act-fria`; monitoraggio dopo l'immissione e incidenti `ai-act-monitoring-incidents`; date di applicazione `ai-act-deadlines` (questa skill non calcola date). Temi senza skill del repo (per esempio sicurezza informatica in generale, protezione dei dati personali) in `not_covered`.

## Rifiuti
In `refused`: giudizio di conformità o di adeguatezza di un'area o del sistema; requisito «soddisfatto» o «rispettato»; punteggio, priorità, elenco di lacune o piano di azioni; decisione sulla categoria di rischio o sul ruolo; contenuto dei requisiti scritto a memoria; parere legale; garanzia; richiesta di segnare VERIFICATO un'evidenza detta solo in chat; calcolo di date di applicazione.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `soggetto`, `sistema`, `ruolo_dichiarato`, `categoria_dichiarata`, `aree`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/high-risk-controls-template.md). Accanto al JSON una sintesi leggibile: le aree con l'evidenza esaminata, dichiarata o mancante, documenti, fonti da consultare, domande, rinvii, rifiuti.

## Stati e esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO (documento o fonte esaminati e datati), DICHIARATO (fornito dall'utente, non riscontrato), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; un dato MANCANTE è `null` e non vale zero. La skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate; NON_APPLICABILE solo per un'area che l'utente dichiara non pertinente.

Regole sulle prove: VERIFICATO richiede `examined` true, `source_ref` e `data_fonte` completa (data del documento, non del messaggio); DICHIARATO richiede una nota che cita il messaggio; DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE richiedono una nota e il dato `null` (per un'area: `descrizione_evidenza` null); CONFLITTO_FONTI richiede in `fonti` almeno due documenti distinti, esaminati e datati, con ciò che ciascuno riporta (`riportato`).

Esito (`outcome`, con `outcome_reason` di almeno 15 caratteri se non COMPLETO), nell'ordine:
- BLOCCATO_DA_DATI: `soggetto`, `sistema`, `ruolo_dichiarato` o `categoria_dichiarata` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: aree con evidenza mancante, da confermare o in conflitto, documenti non esaminati, fonti non incollate, domande, rifiuti o temi non coperti.
- COMPLETO: fatti essenziali DICHIARATO o VERIFICATO, le otto aree con evidenza esaminata (VERIFICATO), dichiarata (DICHIARATO) o NON_APPLICABILE, documenti VERIFICATO, le quattro categorie di fonte VERIFICATO (testi incollati e datati), nessuna domanda, rifiuto o tema non coperto. COMPLETO significa che la mappa è chiusa, non che i requisiti siano soddisfatti.

## Guardrail
- Formule ammesse perché non concludono: la descrizione di un'evidenza con le parole dell'utente o del documento («procedura di riesame dei rischi descritta nella sezione 3»); il nome del tema in una descrizione di fonte («parte sui requisiti dei sistemi ad alto rischio»); nei motivi e nei temi di `refused` e `not_covered` il nome della richiesta rifiutata («giudizio di conformità», «elenco di lacune»); in una domanda aperta («Quale documento descrive la sorveglianza umana?»), mai una domanda chiusa che propone il giudizio («Il requisito è soddisfatto?»); «deve/devono» solo in una domanda sul perimetro della scheda; in `source_ref` la data propria di un documento, mai quella in cui l'utente lo incolla; in `riportato` di una fonte in conflitto ciò che il documento scrive.
- Formule rifiutate dal validatore (euristico) fuori dalla richiesta citata e da `riportato`: «è conforme», «evidenza adeguata / sufficiente / idonea», «requisito soddisfatto / rispettato / coperto», «soddisfa», «rispetta», «area completa / coperta», «priorità alta», «lacuna», «gap», «criticità», «è ad alto rischio» e altre conclusioni su ambito, ruolo, classe di rischio e divieti, consigli, obblighi, garanzie, punteggi, importi, date di applicazione; articoli e allegati fuori dai campi di fonte; campi come `soddisfatto`, `priorita`, `gap`, `adeguatezza`, `conformita`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato, evidenza e documenti collegati, una voce per area, rinvii obbligatori quando ruolo o categoria non sono noti, domande, rifiuti ed esito, e in modo euristico l'assenza di giudizi, norme e termini. Non verifica che i documenti dicano quanto riportato, che le evidenze siano pertinenti o sufficienti, né la correttezza della categoria dichiarata. Per ogni valutazione dei requisiti serve un professionista abilitato. Nessuna registrazione, notifica o contatto con autorità o terzi.

## Fonti ufficiali di partenza
- [AI Act, testo consolidato EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [Regolamento (UE) 2026/1744, Digital Omnibus IA](https://eur-lex.europa.eu/eli/reg/2026/1744/oj)

Categorie da consultare: testo vigente del regolamento (parte sui requisiti dei sistemi ad alto rischio), orientamenti della Commissione, atti dell'Unione che modificano o attuano il regolamento, norme armonizzate o specifiche comuni pubblicate. Verificare consolidamento e aggiornamenti al momento dell'uso; la scheda riporta solo ciò che si legge nei testi incollati.
