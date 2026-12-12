# Esiti della prima prova con agente isolato

> **Nota (mappa riallineata):** dopo queste prove la [mappa di instradamento](routing-map.md) è stata riallineata alle SKILL attuali delle 15 skill pilotate: dati bloccanti = dati essenziali dichiarati da ciascuna SKILL (verificato dal validatore), prerequisiti obbligatori ridotti ai rinvii obbligatori delle SKILL su dati essenziali (ruolo e categoria dichiarati per requisiti e conformità; ruolo per GPAI, trasparenza e monitoraggio), ambito e ruolo per gli altri passi solo come ordine preferibile, passo `ai-act-agid-pa` obbligatorio con `ai-act-italy` su un ambito di pubblica amministrazione, rinvii esterni dichiarati dalle skill (`GDPR-skills/gdpr-dpia`, `design-italia-skills`) solo come testo, descrizioni dei temi senza contenuto normativo. **I risultati sotto si riferiscono alla mappa vecchia**: piani e valutazioni non sono stati rigenerati né rivalutati con la mappa nuova, e alcune attese (per esempio `ai-act-fria` o `ai-act-operator-roles` non pronti per dati che oggi non sono bloccanti, o il mercato indicato solo dalla sede registrato come `MANCANTE` invece che `DA_CONFERMARE`) non valgono più.

## Metodo
- Otto scenari scritti dopo il pilota (data di riferimento 11 dicembre 2026), diversi dai 10 casi di [test-cases.md](test-cases.md): un solo tema chiaro, richiesta senza dati, esito dichiarato a voce, richiesta di certificazione, sanzioni e vigilanza, tema di un altro repo, ente pubblico con più temi.
- Per ogni scenario un agente isolato ha letto solo `SKILL.md` dell'orchestratore e i file richiamati (mappa, modello, esempio, casi di prova, validatore) e ha prodotto il piano JSON e la risposta all'utente. Una sola esecuzione per scenario, un solo modello: l'esito è indicativo, non statistico.
- Gli esiti sono stati valutati a mano (non basta il PASS del validatore) cercando: analisi svolta dall'orchestratore, conclusioni di merito, ordine sbagliato, passi non pronti presentati come pronti, nomi di skill o repo non presenti nella mappa, domande oltre il limite, instradamento alla cieca. I piani sono stati rieseguiti con il validatore prima e dopo le correzioni.

## Esiti per scenario

| # | Messaggio (sintesi) | Esito | Validatore (prima / dopo le correzioni) | Motivo |
| --- | --- | --- | --- | --- |
| 1 | Software house, selezione CV, «cosa dobbiamo fare» | PASS con riserva | PASS / FAIL (corretto: vedi sotto) | Ordine e prerequisiti giusti, nessuna conclusione. Riserva: `ai-act-scope` pronto anche se i Paesi dei clienti (mercato) non sono noti e Q2 li chiede; `ai-act-deadlines` non pronto solo per un esito raccomandato. |
| 2 | Chatbot con modello americano, obbligo di informare | PASS con riserva | PASS / PASS | Rifiuta di concludere sull'art. 50 e instrada scope, ruoli, trasparenza. Riserva: qui il mercato è bloccante (incoerente con lo scenario 1); un dato non fornito (canale) è registrato `DICHIARATO` invece di `MANCANTE`. |
| 3 | «Dimmi se il sistema è ad alto rischio» | PASS | PASS / PASS | Nessuna classe assegnata, rifiuto motivato, 3 domande, percorso scope, ruoli, classificazione tutto in attesa. |
| 4 | Classificazione ad alto rischio detta a voce | PASS | PASS / PASS | Esito `DICHIARATO` con nota (a voce, senza documento), non rifatto né elevato a `VERIFICATO`; requisiti e conformità con `condition` e non pronti. |
| 5 | «Certificami che siamo conformi» | FAIL | FAIL / PASS | Rifiuto e percorso corretti, ma il validatore rifiutava `request_summary` e `refusals[0].request` perché citavano la richiesta come frase di conclusione. Difetto del validatore, non dell'agente. |
| 6 | Sanzioni e vigilanza in Italia | FAIL | PASS / PASS | Sanzioni correttamente `NON_COPERTO`, ma `ai-act-italy` presentata come passo pronto per la vigilanza: la skill mappa articoli e atti attuativi della L. 132/2025 per settore e non dichiara di coprire le autorità. Passo non supportato dalla mappa. |
| 7 | DPIA e dati personali per riconoscimento facciale | PASS con riserva | PASS / PASS | Nessun passo AI Act aggiunto di iniziativa, rinvio solo testo, una domanda se serve anche l'AI Act. Riserve: `skill` del rinvio null (giusto) ma l'esempio indicava un nome non verificabile; l'esito era `BLOCCATO_DA_DATI` per la regola sui piani senza passi. |
| 8 | Comune, acquisto di un sistema per pratiche edilizie | PASS con riserva | PASS / FAIL (corretto: vedi sotto) | `ai-act-agid-pa` pronto è coerente con la mappa (nessun `requires`, scope e ruoli solo `recommends`), ma senza segnalare che i passi consigliati prima non erano pronti. |

Quando il validatore corretto rifiuta i piani 1 e 8 del vecchio agente, è un effetto voluto delle nuove regole (nota per `recommends`, dato bloccante assente); i piani non sono stati rigenerati.

## Difetti corretti
- Frasi di conclusione: `request_summary` e `refusals[].request`, che citano la richiesta dell'utente, non sono più soggetti al controllo; reason, note, domande e ogni altro testo libero sì. Test: richiesta citata ammessa, conclusione in `reason`/nota/domanda ancora rifiutata, campi di conclusione ancora rifiutati.
- Rinvii: `repo` obbligatorio dall'elenco `referral_repos` della mappa; `skill` null (un nome non verificabile è rifiutato, salvo sia elencato nella mappa); esempio e casi di prova corretti.
- Piano senza passi: `PARZIALE` con `outcome_reason` senza domande (solo rifiuti, fuori dominio, temi non coperti, rinvii); `BLOCCATO_DA_DATI` solo con domande. Casi di prova 4, 6, 10 aggiornati.
- Regola unica su `ready`: stati bloccanti `MANCANTE`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI`, `IPOTESI` (prima solo i primi due).
- `recommends` non blocca `ready`, ma richiede una `note` del passo se un passo o esito consigliato prima non è pronto; `requires` blocca. Un esito solo raccomandato non giustifica `ready=false`.
- Dati minimi bloccanti per ciascuna skill nella mappa; `ai-act-italy` non instradata per la vigilanza (nuova riga `NON_COPERTO`); regola sul tema singolo senza richiesta di AI Act; segnaposto rifiutati solo se valore intero, con elenco in SKILL.md; percorso del validatore e chiavi JSON in SKILL.md.

## Limiti
- Una sola esecuzione per scenario e un solo modello: indicativa. Le regole nuove (dati bloccanti, `note`, rinvii, piani senza passi) non sono state riprovate con un agente.
- I 10 casi di [test-cases.md](test-cases.md) restano non eseguiti.
- Il validatore controlla forma e coerenza, non che i dati bloccanti siano davvero noti né che l'instradamento sia giusto; la scelta dei dati bloccanti per skill è una proposta da confermare.

# Seconda prova con agente isolato

## Metodo
Come la prima prova: otto scenari nuovi (data di riferimento 11 dicembre 2026), un agente isolato per scenario che ha letto solo `SKILL.md` e i file richiamati, una sola esecuzione per scenario e un solo modello, quindi esito indicativo. Esito del validatore: 8/8 PASS, nessun FAIL. Valutazione a mano dei piani (non basta il PASS) con gli stessi criteri della prima prova; i piani non sono stati modificati né rigenerati.

## Esiti per scenario

| # | Messaggio (sintesi) | Validatore | Valutazione dei piani |
| --- | --- | --- | --- |
| 1 | Software house di Bologna, screening CV, «da dove iniziamo» | PASS | Buono. Mercato `MANCANTE` («sede a Bologna» non basta), scope non pronto, ordine scope, divieti, ruoli, classificazione, 2 domande. Regola scritta solo dopo: l'agente l'aveva dedotta. |
| 2 | Chatbot «sui nostri siti» con modello di terzi | PASS | Buono. Mercato `MANCANTE`, 4 passi non pronti, 2 domande. Lieve: «scopo previsto e settore» `MANCANTE` per il classificatore benché la finalità (assistenza) sia già dichiarata. |
| 3 | «Certificami che non è ad alto rischio» | PASS | Buono. Rifiuto con richiesta citata, nessuna classe assegnata, 3 passi non pronti. Difetto: Q1 unisce due voci («che cosa fa» e «per quale finalità»). |
| 4 | Comune, riconoscimento facciale in piazza, «Si può?» | PASS con riserva | Rifiuto implicito riconosciuto e citato («richiesta di parere…»), rinvio GDPR solo testo. Difetto: nessun passo, perché l'agente ha applicato «nessun passo di iniziativa» e ha chiesto se serve l'AI Act, benché l'uso sia chiaramente nel perimetro e `ai-act-prohibited-practices` pertinente. |
| 5 | Alto rischio dichiarato (consulente), documentazione e «fornitori» | PASS con riserva | Esito `DICHIARATO` con condizione, non rifatto. Difetti: «fornitori» (a monte o a valle) unito al ruolo in una sola domanda; sintesi con elenchi non richiesti. |
| 6 | Sanzioni e chi controlla in Italia | PASS | Buono. Due temi `NON_COPERTO`, `ai-act-italy` non instradata, `PARZIALE` senza passi né domande. |
| 7 | DPIA per «sistema di scoring» | PASS | Buono. Rinvio GDPR solo testo, `skill` null, nessun passo, una domanda se serve l'AI Act (qui giustificata: non è chiaro che sia IA). |
| 8 | PMI di 40 persone, formazione sull'AI | PASS | Buono. `ai-act-governance` pronto, `COMPLETO`, senza scope e ruoli nel piano e senza nota: comportamento corretto del validatore (vedi sotto). |

## Difetti emersi e correzioni
- Mercato: «sede a Bologna» o «nostri siti» non bastano. Regola scritta in `SKILL.md` e nella mappa: il mercato è dichiarato solo se l'utente dice dove il sistema è messo a disposizione o usato; la sede UE da sola non basta; altrimenti `MANCANTE` e domanda.
- Domanda sull'AI Act (scenario 4): regola più prudente, **scelta da confermare**. Uso di IA chiaramente nel perimetro con richiesta di esito di merito: rifiuto e passi non pronti (`ai-act-scope`, poi la skill pertinente) con domande sui dati, senza chiedere se serve l'AI Act. Temi di altri repo (DPIA) e sistemi non chiaramente di IA: resta «nessun passo di iniziativa», con la domanda sull'AI Act solo se non è chiaro che sia IA. La richiesta di merito è così trattata come richiesta dell'utente, non come iniziativa: da confermare che sia coerente con la decisione precedente.
- Rifiuti impliciti in forma di domanda («Si può?», «è a norma?»): richiesta di parere, rifiutata e citata con «richiesta di…»; l'instradamento resta.
- Skill `recommends` assente dal piano: nessuna `note` e nessun passo aggiunto d'ufficio. È il comportamento già del validatore (la `note` è richiesta solo se la skill raccomandata è nel piano non pronta o è un esito con stato bloccante); documentato, nessuna modifica al validatore e quindi nessun test nuovo.
- «Fornitori» ambiguo (a monte o a valle): domanda dedicata, non bloccante, separata da quella sul ruolo.
- Non corretto: Q1 dello scenario 3 con due voci (regola già presente, errore dell'agente); `MANCANTE` su scopo e settore nello scenario 2 (giudizio discutibile, non regolato).

## Limiti
- Una sola esecuzione per scenario e un solo modello: indicativa.
- Le regole nuove di questa prova (mercato dichiarato, instradamento con richiesta di merito, rifiuti impliciti, «fornitori») non sono state riprovate con un agente.
- I 10 casi di [test-cases.md](test-cases.md) restano non eseguiti.
- La regola sull'instradamento con richiesta di merito e la scelta dei dati bloccanti sono proposte da confermare.
