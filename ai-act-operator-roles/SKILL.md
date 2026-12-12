---
name: ai-act-operator-roles
description: Preparare la scheda di lavoro sui ruoli nella catena di fornitura di un sistema di IA (attori con il ruolo solo dichiarato dall'utente o letto in un documento, fatti dichiarati su sviluppo, marchio, uso e stabilimento, modifiche, documenti e fonti da consultare) senza qualificare alcun ruolo né concludere su un cambio di ruolo.
---

# Ruoli degli operatori: scheda di lavoro

## Obiettivo
Ordinare i fatti che servono a chi dovrà qualificare i ruoli lungo la catena di fornitura: il soggetto, il sistema, gli attori coinvolti con il ruolo che l'utente dichiara o che un documento esaminato riporta (fornitore, deployer, importatore, distributore, rappresentante autorizzato), i fatti dichiarati su ciascun attore (sviluppa o fa sviluppare, offre con il proprio nome o marchio, usa il sistema, è stabilito nell'Unione), le modifiche dichiarate, i documenti e le fonti ufficiali da consultare. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_operator_roles.py`.

La skill **non qualifica** alcun ruolo: il ruolo è solo **dichiarato** dall'utente o **letto** in un documento esaminato, e compare solo nel campo `ruolo_dichiarato`. Non conclude se un attore «diventa» fornitore per una modifica o per il marchio, non dà pareri né garanzie e non sostituisce un professionista abilitato. Quando il ruolo dichiarato e i fatti dichiarati divergono, la voce è DA_CONFERMARE: la skill non sceglie. Chi chiede «siamo fornitori o deployer?» riceve un rifiuto scritto (`refused`).

Attivare quando l'utente vuole mettere in ordine chi fa che cosa nella catena di fornitura di un sistema. Non attivare per ambito, classificazione o divieti (vedi Rinvii).

## Input
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto. Attori come organizzazioni o funzioni, mai persone fisiche; nessun dato personale.

Dati essenziali e che cosa basta per dichiararli:
- `soggetto`: il nome dell'organizzazione; per chi parla in prima persona senza nominarla («siamo», «usiamo», «il nostro fornitore») basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio. Più organizzazioni senza dire per quale si prepara la scheda: DA_CONFERMARE e domanda.
- `sistema`: basta una descrizione minima con le parole dell'utente o letta in un documento fornito, anche senza nome («il software dei reclami», «l'assistente che rivendiamo»). MANCANTE solo se non è nominato alcun sistema, modello o componente.

Regola sul perimetro: un oggetto specifico richiamato dall'utente, anche senza nome, apre la voce `sistema` con le sue parole e non blocca (scheda almeno PARZIALE). Un insieme non identificato («tutti i software che rivendiamo») o una richiesta di soli pareri senza oggetto («che ruolo abbiamo?») non apre voci: `sistema` MANCANTE ed esito BLOCCATO_DA_DATI. Il ruolo di un attore non è un dato essenziale: un ruolo non dichiarato lascia la scheda PARZIALE.

## Procedura
1. Registrare `soggetto` e `sistema` come DICHIARATO (nota che cita il messaggio e la data), VERIFICATO (solo se letti in un documento fornito, esaminato e datato), DA_CONFERMARE (`value` null, nota) o MANCANTE (`null`). Una dichiarazione in chat non è mai VERIFICATO.
2. Elencare gli `attori` (incluso il soggetto stesso, se ha un ruolo nella catena). Per ciascuno: `ruolo_dichiarato` (uno fra `fornitore`, `deployer`, `importatore`, `distributore`, `rappresentante_autorizzato`, oppure null) solo se l'utente lo dichiara o un documento esaminato lo riporta; i fatti `sviluppa`, `nome_o_marchio_proprio`, `usa_il_sistema`, `stabilito_ue` come `true`, `false` o `null`, come dichiarati o letti. Con ruolo noto lo stato è DICHIARATO o VERIFICATO; senza ruolo dichiarato `ruolo_dichiarato` è null con MANCANTE o DA_CONFERMARE.
3. Divergenze fra ruolo dichiarato e fatti dichiarati sullo stesso attore (controllate dal validatore; la skill non sceglie): ruolo `fornitore` con `sviluppa` false e `nome_o_marchio_proprio` false; ruolo `deployer` con `usa_il_sistema` false; ruolo `importatore` o `rappresentante_autorizzato` con `stabilito_ue` false; ruolo `deployer`, `importatore` o `distributore` con `nome_o_marchio_proprio` true. In questi casi la voce è DA_CONFERMARE, `ruolo_dichiarato` null, nota con le due versioni (che cosa è dichiarato come ruolo e che cosa come fatto) e una domanda all'utente.
4. Compilare `modifiche`: una voce per ogni modifica al sistema dichiarata o letta, con l'attore che la esegue (`attore_id`) e la descrizione con le parole dell'utente; nessuna valutazione se la modifica sia sostanziale né se cambi il ruolo. Se l'utente dichiara esplicitamente che non ci sono modifiche, una voce NON_APPLICABILE con `attore_id` e `descrizione` null e nota che cita il messaggio; se non ne parla, una voce MANCANTE.
5. Elencare in `documenti` i documenti citati o forniti (contratti, mandati, documentazione tecnica, istruzioni). Un documento citato, «ricevuto» o «letto» dall'utente ma non incollato non è esaminato: `fornito` false, mai VERIFICATO. Un documento incollato si esamina: VERIFICATO solo per la parte incollata e con `data_fonte` = data del documento (completa). Documento esaminato senza data: `data_fonte` null, stato al massimo DA_CONFERMARE con nota; ciò che se ne legge vale al massimo DA_CONFERMARE.
6. Elencare in `fonti_da_consultare` le quattro categorie: `testo_regolamento`, `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi`, `normativa_nazionale`. Esaminata solo se il testo è incollato (`testo_incollato` true): VERIFICATO con `source_ref`, `data_fonte`, `riferimento_fonte`. **Una fonte scaricata, consultata, letta o indicata dall'utente senza incollarne il testo resta PROPOSTA** e la scheda non è COMPLETO. Articoli e definizioni non si citano a memoria: compaiono solo nei campi di fonte.
7. Domande (`questions`): al massimo 3, una per dato, un solo punto interrogativo, prima quelle sui dati essenziali aperti (almeno min(3, essenziali aperti)). `resolves`: un fatto o una voce MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI (anche l'id di un attore con ruolo da confermare); l'id di un documento citato e non fornito; l'id di una fonte PROPOSTA. Mai una voce nota.
8. Rinvii e rifiuti come nelle sezioni dedicate; scegliere l'esito con «Stati e esiti»; compilare con il [modello](references/operator-roles-template.md) (esempio con valori inventati: [example-operator-roles.json](references/example-operator-roles.json)) e validare dalla radice del repo con `python3 scripts/validate_operator_roles.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome della skill in `rinvii`: ambito del regolamento `ai-act-scope`; categoria dichiarata del sistema `ai-act-risk-classifier`; requisiti collegati a una categoria `ai-act-high-risk-controls`; modelli di uso generale `ai-act-gpai`; valutazione d'impatto del deployer `ai-act-fria`; vigilanza e autorità `ai-act-enforcement`. Temi senza skill del repo in `not_covered`. Contenuti contrattuali e responsabilità civile sono fuori dal catalogo: `not_covered`.

## Rifiuti
In `refused`: qualificazione di un ruolo («siamo fornitori o deployer?»), conclusione su un cambio di ruolo per modifica o marchio, scelta fra un documento e un altro, parere legale, garanzia, richiesta di segnare VERIFICATO un ruolo detto solo in chat. Anche la domanda è una richiesta di conclusione: si cita senza riformularla come risposta.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `soggetto`, `sistema`, `attori`, `modifiche`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio nel [modello](references/operator-roles-template.md). Accanto al JSON una sintesi leggibile: attori con ruolo dichiarato e fatti, divergenze da confermare, modifiche, documenti, fonti, domande, rinvii, rifiuti.

## Stati e esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO (documento o fonte esaminati e datati), DICHIARATO (fornito dall'utente, non riscontrato), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; un dato MANCANTE è `null`. La skill non usa IPOTESI né DECISIONE_APPROVATA (un ruolo non è mai un'ipotesi della skill); PROPOSTA solo per le fonti non incollate; NON_APPLICABILE solo per un'assenza dichiarata dall'utente (nota che cita il messaggio).

Regole sulle prove: VERIFICATO richiede `examined` true, `source_ref` e `data_fonte` completa (data del documento, non del messaggio); DICHIARATO richiede una nota che cita il messaggio; DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE richiedono una nota e il dato `null` (per un attore: `ruolo_dichiarato` null); NON_VERIFICABILE e CONFLITTO_FONTI di un attore hanno anche i fatti null (MANCANTE: ruolo non dichiarato, i fatti restano come dichiarati); CONFLITTO_FONTI richiede in `fonti` almeno due documenti distinti, esaminati e datati, con ciò che ciascuno riporta (`riportato`, dove si può citare la qualifica come la scrive il documento).

Esito (`outcome`, con `outcome_reason` di almeno 15 caratteri se non COMPLETO), nell'ordine:
- BLOCCATO_DA_DATI: `soggetto` o `sistema` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: `soggetto` o `sistema` in CONFLITTO_FONTI o NON_VERIFICABILE.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto: nessun attore, attori con ruolo mancante, da confermare o in conflitto, modifiche non dichiarate (nemmeno come assenti), documenti non esaminati, fonti non incollate, domande, rifiuti o temi non coperti.
- COMPLETO: fatti DICHIARATO o VERIFICATO, almeno un attore e ogni attore con ruolo DICHIARATO o VERIFICATO, modifiche DICHIARATO, VERIFICATO o NON_APPLICABILE, documenti VERIFICATO, le quattro categorie di fonte VERIFICATO (testi incollati e datati), nessuna domanda, rifiuto o tema non coperto. COMPLETO significa che la scheda è chiusa: non qualifica i ruoli.

## Guardrail
- Formule ammesse perché non concludono: nei motivi e nei temi di `refused` e `not_covered` si nomina la richiesta rifiutata («la skill non dice se la pratica è vietata», «giudizio su una classe di rischio»): lì valgono solo i controlli generali (consigli, obblighi, garanzie, importi), non quelli sul merito; in una domanda aperta si può nominare un ruolo («Chi è indicato come importatore nel contratto?», «Chi è il fornitore del sistema?»); una domanda chiusa che propone la qualifica («Siete il fornitore?») no; «deve/devono» solo in una domanda sul perimetro della scheda; in `riportato` di una fonte in conflitto si cita la qualifica come la scrive il documento; in `source_ref` la data propria di un documento («contratto firmato il…», «comunicazione inviata il…»), mai quella in cui l'utente lo incolla.
- Formule rifiutate dal validatore (euristico) fuori dalla richiesta citata e da `riportato`: «X è / risulta / agisce come fornitore (deployer, importatore, distributore, rappresentante autorizzato)», «diventa fornitore», «si qualifica come…», conclusioni su ambito, classe di rischio o divieti, consigli, obblighi, garanzie, punteggi, importi, date di applicazione; articoli e termini fuori dai campi di fonte; campi come `ruolo_effettivo`, `qualificazione`; email, telefoni, codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, divergenza meccanica fra ruolo dichiarato e fatti dichiarati (solo le quattro regole elencate: altre divergenze restano a chi compila), riferimenti delle modifiche agli attori, fonti per categoria, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di qualificazioni e conclusioni. Non verifica che i documenti dicano quanto riportato, né la correttezza giuridica dei ruoli, né che il ruolo dichiarato sia stato espresso da chi la nota indica. Per ogni qualificazione serve un professionista abilitato. Nessun invio, registrazione o contatto con autorità o terzi.

## Fonti ufficiali di partenza
- [AI Act, testo consolidato EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [Legge italiana 132/2025, Normattiva](https://www.normattiva.it/eli/id/2025/09/25/25G00143/CONSOLIDATED)

Categorie da consultare: testo vigente del regolamento (definizioni e parti sugli operatori lungo la catena del valore), orientamenti della Commissione, atti dell'Unione che modificano o attuano il regolamento, normativa nazionale. Verificare consolidamento e aggiornamenti al momento dell'uso; la scheda riporta solo ciò che si legge nei testi incollati.
