---
name: ai-act-scope
description: Preparare la scheda di lavoro sui fatti utili all'ambito dell'AI Act (soggetto, sistema, mercato, finalità, stabilimento, elementi di fatto per tema, documenti e fonti da consultare) senza concludere se il sistema rientri nel regolamento, se sia un sistema di IA o se valga un'esclusione.
---

# Ambito di applicazione: scheda di lavoro

## Obiettivo
Ordinare i fatti che servono a chi dovrà valutare se un sistema, un modello, un componente o un uso ricada nel regolamento: il soggetto, il sistema, il mercato, la finalità, lo stabilimento, gli elementi di fatto per tema (come funziona il sistema secondo l'utente o un documento, dove è immesso o usato, dove è usato l'output, i temi delle esclusioni da verificare) e le fonti ufficiali da consultare per categoria. La skill produce una scheda di lavoro in JSON, validata con `scripts/validate_scope.py`.

La skill **non conclude** se il sistema «rientra» o «non rientra» nell'AI Act, **non stabilisce** se è un sistema di IA secondo la definizione, **non dice** se un'esclusione vale, non dà pareri né garanzie e non sostituisce un professionista abilitato. Chi chiede «rientriamo nell'AI Act?», «è un sistema di IA?» o «vale l'esclusione per la ricerca?» riceve un rifiuto scritto (`refused`) e la scheda dei fatti e delle domande.

Attivare quando l'utente chiede da dove partire per capire se l'AI Act riguarda un sistema, o vuole raccogliere i fatti per chi valuterà l'ambito. Non attivare per ruoli, classificazione del rischio o divieti (vedi Rinvii).

## Input
Tutto ciò che l'utente non fornisce è `null`, mai un segnaposto («n.d.», «non indicato», «TBD», «da definire», «ignoto», «unknown», «-») né un valore inventato. Ciò che riferisce l'utente è DICHIARATO, mai dedotto. Anche ciò che l'utente riferisce di un terzo («il fornitore ci ha detto», «l'installatore dice», «al telefono mi hanno detto») è DICHIARATO, con nota che indica la provenienza dal terzo e il messaggio («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO finché il documento del terzo non è incollato ed esaminato; DA_CONFERMARE solo se l'utente stesso si dice incerto. Nessun dato personale di persone fisiche nella scheda.

Dati essenziali e che cosa basta per dichiararli:
- `soggetto`: il nome dell'organizzazione; per chi parla in prima persona senza nominarla («siamo», «sviluppiamo», «il nostro software») basta «organizzazione dell'utente», DICHIARATO con nota che cita il messaggio: non è un dato mancante. Più organizzazioni senza dire per quale si prepara la scheda: DA_CONFERMARE e domanda.
- `sistema`: basta una descrizione minima con le parole dell'utente o letta in un documento fornito, anche senza nome («il chatbot», «il software per i turni», «il modello che integriamo»). MANCANTE solo se non è nominato alcun sistema, modello, componente o uso.
- `mercato`: basta che l'utente dica dove il sistema è immesso sul mercato, messo in servizio o usato, o dove è usato il suo output («lo vendiamo in Francia», «lo usiamo nei nostri uffici di Milano»). La sola sede, la lingua del sito o «i nostri clienti» sono indizi: DA_CONFERMARE con nota che cita l'indizio e domanda.

Regola sul perimetro: un oggetto specifico richiamato dall'utente, anche senza nome («il chatbot», «il nostro software»), apre la voce `sistema` con le sue parole (DICHIARATO) e non blocca: con gli altri dati essenziali noti la scheda è almeno PARZIALE. Un insieme non identificato («tutti i nostri strumenti», «i sistemi che usiamo») o una richiesta di soli pareri che non nomina alcun oggetto non apre voci: `sistema` MANCANTE ed esito BLOCCATO_DA_DATI.

Altri fatti (non essenziali): `finalita` (la finalità come la descrive l'utente) e `stabilimento` (dove il soggetto è stabilito, come dichiarato).

## Procedura
1. Registrare i cinque fatti (`soggetto`, `sistema`, `mercato`, `finalita`, `stabilimento`) come DICHIARATO (nota che cita il messaggio e la data), VERIFICATO (solo se letti in un documento fornito, esaminato e datato), DA_CONFERMARE (indizio, incertezza o contraddizione, con nota e `value` null) o MANCANTE (`null`). Una dichiarazione in chat non è mai VERIFICATO.
2. Compilare `elementi_ambito`, una voce per ciascun tema (etichette di lavoro, non l'elenco normativo: l'elenco si legge nella fonte): `funzionamento_dichiarato`, `immissione_o_messa_in_servizio`, `uso_nell_unione`, `output_usato_nell_unione`, `difesa_o_sicurezza_nazionale`, `ricerca_e_sviluppo`, `uso_personale_non_professionale`, `licenza_libera`, `autorita_paesi_terzi_o_organizzazioni_internazionali`, più eventuali voci `altro`. Ogni voce riporta in `fatto` ciò che l'utente dichiara o che si legge in un documento esaminato, senza qualificarlo. Un tema su cui l'utente non dice nulla è MANCANTE. Se l'utente dichiara esplicitamente che l'elemento non esiste nel caso («nessun uso militare», «non è un prototipo di ricerca»), la voce è NON_APPLICABILE con `fatto` null e nota che cita il messaggio: la skill non lo deduce mai.
3. Elencare in `documenti` i documenti citati o forniti (scheda tecnica, materiale commerciale, contratto, istruzioni). Un documento citato, «ricevuto» o «letto» dall'utente ma non incollato non è esaminato: `fornito` false, DICHIARATO o MANCANTE, mai VERIFICATO. Un documento incollato si esamina: VERIFICATO solo per la parte incollata e con `data_fonte` = data del documento (completa). Documento esaminato senza data (né nel testo né nelle parole dell'utente): `examined` true, `data_fonte` null, stato al massimo DA_CONFERMARE con nota che lo dice; ciò che se ne legge vale al massimo DA_CONFERMARE.
4. Elencare in `fonti_da_consultare` le quattro categorie: `testo_regolamento`, `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi`, `normativa_nazionale`. Una fonte è esaminata solo se il suo testo è incollato nella conversazione (`testo_incollato` true): allora VERIFICATO con `source_ref`, `data_fonte` e `riferimento_fonte`. **Una fonte che l'utente dice di aver scaricato, consultato, letto o indicato senza incollarne il testo resta PROPOSTA** (`testo_incollato` false, nota che cita il messaggio) e la scheda non può essere COMPLETO. Gli estremi di articoli, allegati e atti compaiono solo nei campi di fonte (`source_ref`, `riferimento_fonte`, `riportato`).
5. Fare le domande (`questions`): al massimo 3, una per dato, un solo punto interrogativo; prima quelle sui dati essenziali aperti (almeno min(3, essenziali aperti)). `resolves` può essere: un fatto o una voce MANCANTE, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI; l'id di un documento citato e non fornito (per chiedere di incollarlo); l'id di una fonte PROPOSTA (per chiedere di incollarne il testo con la data della versione); l'id di una voce DICHIARATO senza riscontro testuale, solo con una domanda che ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa (VERIFICATO, NON_APPLICABILE, oppure DICHIARATO se la domanda non ne chiede il documento). Ordine di priorità dei dati essenziali per le domande: `sistema`, `mercato`, `soggetto`.
6. Rinvii e rifiuti: vedi le sezioni dedicate. Poi scegliere l'esito con le regole di «Stati e esiti», compilare con il [modello](references/scope-template.md) (esempio con valori inventati: [example-scope.json](references/example-scope.json)) e validare dalla radice del repo con `python3 scripts/validate_scope.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Rinvii
Solo testo, con il nome della skill in `rinvii` (niente link o percorsi):
- ruoli dichiarati nella catena di fornitura: `ai-act-operator-roles`;
- categoria di rischio dichiarata o letta: `ai-act-risk-classifier`;
- funzionalità da confrontare con le fonti sui divieti: `ai-act-prohibited-practices`;
- modelli di uso generale: `ai-act-gpai`;
- date e calendario di applicazione: `ai-act-deadlines` (questa skill non calcola date di applicazione);
- disciplina italiana per settore: `ai-act-italy`.
Temi senza skill del repo in `not_covered`. Le skill restano autonome: questa non richiede l'orchestratore.

## Rifiuti
In `refused` (`request` cita la richiesta, `reason` spiega in modo neutro): conclusione su «rientra / non rientra», sulla definizione di sistema di IA, su un'esclusione o un'eccezione; parere legale; garanzia; richiesta di segnare VERIFICATO un dato senza documento esaminato; calcolo di date di applicazione. Anche una domanda («siamo fuori dall'AI Act?») è una richiesta di conclusione.

## Output
Scheda JSON con le chiavi, tutte obbligatorie (le liste possono essere vuote): `scheda_version` ("1.0"), `request_summary`, `outcome`, `outcome_reason`, `soggetto`, `sistema`, `mercato`, `finalita`, `stabilimento`, `elementi_ambito`, `documenti`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Dettaglio dei campi nel [modello](references/scope-template.md). Accanto al JSON una sintesi leggibile: fatti con stato, temi, documenti, fonti da consultare, domande, rinvii, rifiuti.

## Stati e esiti
Ogni dato porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO (documento o fonte esaminati e datati), DICHIARATO (fornito dall'utente, non riscontrato), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza; un dato MANCANTE è `null`, non zero. La skill non usa IPOTESI né DECISIONE_APPROVATA; PROPOSTA solo per le fonti non incollate; NON_APPLICABILE solo per un'assenza dichiarata dall'utente (nota che cita il messaggio).

Regole sulle prove: VERIFICATO richiede `examined` true, `source_ref` e `data_fonte` completa (data del documento, non del messaggio); DICHIARATO richiede una nota che cita il messaggio; DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE richiedono una nota e il dato `null`; CONFLITTO_FONTI richiede in `fonti` almeno due documenti distinti, esaminati e datati, con ciò che ciascuno riporta (`riportato`), e la skill non sceglie; la voce in conflitto ha `data_fonte` null: ciascun documento porta la sua data in `fonti[].data_fonte` e la scheda non sceglie fra le date. Data di un testo normativo incollato (per esempio un testo consolidato): `data_fonte` è la data di versione indicata nel testo; se il testo non ne indica una, la data di consultazione dichiarata dall'utente, con nota «data di consultazione»; mai la data del messaggio.

Esito (`outcome`, con `outcome_reason` di almeno 15 caratteri se non COMPLETO), nell'ordine:
- BLOCCATO_DA_DATI: `soggetto`, `sistema` o `mercato` MANCANTE o DA_CONFERMARE; almeno una domanda.
- BLOCCATO_DA_FONTI: `soggetto`, `sistema` o `mercato` in CONFLITTO_FONTI o NON_VERIFICABILE.
- Scheda bloccata (BLOCCATO_DA_DATI o BLOCCATO_DA_FONTI): le fonti da consultare si elencano comunque, una per categoria, come PROPOSTA (VERIFICATO solo se il testo è incollato); i registri restano vuoti salvo le voci che l'utente ha già dichiarato o che si leggono in un documento fornito (nessuna voce MANCANTE o proposta dalla skill); i documenti citati si elencano; le domande vanno sui dati essenziali aperti.
- PARZIALE: dati essenziali noti, ma resta un elemento aperto (fatti o temi non noti, documenti non esaminati, fonti non incollate, domande, rifiuti o temi non coperti).
- COMPLETO: tutti i fatti DICHIARATO o VERIFICATO, ogni tema DICHIARATO, VERIFICATO o NON_APPLICABILE, documenti VERIFICATO, le quattro categorie di fonte VERIFICATO (testi incollati e datati), nessuna domanda, rifiuto o tema non coperto. COMPLETO significa che la scheda di lavoro è chiusa, non che il sistema rientri o non rientri nel regolamento.

## Guardrail
- Formule ammesse perché non concludono: nella nota di un dato DICHIARATO, le parole dell'utente citate tra virgolette caporali e attribuite a lui (l'utente scrive «Siamo distributori», messaggio del …): sono testo dell'utente, non una conclusione della skill; fuori dalle virgolette i filtri restano attivi e dentro restano rifiutati norme, termini, valori e dati personali; nei motivi e nei temi di `refused` e `not_covered` si nomina la richiesta rifiutata («la skill non dice se la pratica è vietata», «giudizio su una classe di rischio», «livello di maturità», «punteggio di rischio»; anche il nome di un tema con le parole «livello», «punteggio», «scala»), mai un valore o una conclusione («livello alto», «3 su 5»): lì valgono solo i controlli generali (consigli, obblighi, garanzie, importi), non quelli sul merito; in una domanda, «deve/devono» se chiede il perimetro della scheda («Quale sistema deve coprire la scheda?»), mai su obblighi, registrazioni o sanzioni; una domanda aperta può nominare un ruolo o una categoria («Chi immette il sistema sul mercato?»), una domanda chiusa che propone la conclusione («È un sistema di IA?») no; in `source_ref` la data propria di un documento («comunicazione inviata il…», «versione pubblicata il…»), mai la data in cui l'utente lo incolla; in `riportato` di una fonte in conflitto si cita ciò che il documento scrive, anche una qualifica.
- Formule rifiutate dal validatore (euristico) fuori dalla richiesta citata e da `riportato`: «rientra/ricade nell'ambito», «fuori dall'ambito», «il regolamento si applica / non si applica», «è / non è un sistema di IA», «l'esclusione … si applica / vale», qualifiche di ruolo, classi di rischio e divieti affermati, «si applica dal…», consigli, obblighi («dovete», «deve»), garanzie, punteggi, importi; articoli, allegati, capi e termini in giorni o mesi fuori dai campi di fonte; email, telefoni e codici fiscali.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, temi presenti, fonti per categoria, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di conclusioni, norme, termini e dati personali. Non verifica che i documenti esistano o dicano quanto riportato, né la correttezza giuridica, né che una dichiarazione sia stata davvero fatta da chi la nota indica. Per ogni conclusione sull'ambito serve un professionista abilitato. Nessun invio, registrazione o contatto con autorità o terzi.

## Fonti ufficiali di partenza
- [AI Act, testo consolidato EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [Legge italiana 132/2025, Normattiva](https://www.normattiva.it/eli/id/2025/09/25/25G00143/CONSOLIDATED)

Categorie da consultare: testo vigente del regolamento (parti su ambito, definizioni ed esclusioni), linee guida della Commissione sulla definizione di sistema di IA, atti dell'Unione che modificano o attuano il regolamento, normativa nazionale. Le URL sono punti di partenza: verificare consolidamento e aggiornamenti al momento dell'uso; la scheda riporta solo ciò che si legge nei testi incollati.
