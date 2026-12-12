# AI Act Skills

Catalogo di 16 skill per analisi documentale e normativa AI Act, con disciplina UE e italiana: 15 skill di analisi autonome e un orchestratore di instradamento.

**Stato:** prima versione operativa documentale, non validazione giuridica né certificazione di conformità. Tutte le 15 skill di analisi autonome sono al modello pilota (`ai-act-enforcement` e i lotti 1, 2 e 3): ciascuna produce una scheda di lavoro JSON con modello, esempio con valori inventati, 10 casi di prova e un validatore verificato in CI. Ogni skill di analisi può essere invocata indipendentemente; l'orchestratore è facoltativo. I casi di prova delle 15 skill di analisi sono stati eseguiti una volta con un agente isolato (prima prova cieca, 2026-12-12): esiti e decisioni in `references/eval-results.md` di ciascuna skill.

## Skill disponibili

| Skill | Competenza |
| --- | --- |
| [`ai-act-scope`](ai-act-scope/SKILL.md) | Ambito di applicazione: scheda dei fatti dichiarati o letti (soggetto, sistema, mercato, temi) e delle fonti da consultare, senza concludere se il sistema rientri, se sia un sistema di IA o se valga un'esclusione |
| [`ai-act-operator-roles`](ai-act-operator-roles/SKILL.md) | Ruoli degli operatori: scheda degli attori con ruolo solo dichiarato o letto, fatti dichiarati, modifiche e fonti da consultare, senza qualificare ruoli; ruolo e fatti divergenti restano da confermare |
| [`ai-act-prohibited-practices`](ai-act-prohibited-practices/SKILL.md) | Pratiche vietate: registro delle funzionalità dichiarate con le fonti da consultare, senza giudicare se una pratica sia vietata né applicare eccezioni |
| [`ai-act-risk-classifier`](ai-act-risk-classifier/SKILL.md) | Classificazione del rischio: fatti pertinenti e classificazione solo dichiarata o letta per categoria, con le fonti da consultare, senza decidere classi, allegati o eccezioni |
| [`ai-act-high-risk-controls`](ai-act-high-risk-controls/SKILL.md) | Requisiti dei sistemi ad alto rischio: mappa delle evidenze per area di requisito (esaminata, dichiarata, mancante), con categoria e ruolo solo dichiarati o letti, senza giudizi di conformità o adeguatezza, priorità o punteggi |
| [`ai-act-conformity`](ai-act-conformity/SKILL.md) | Valutazione della conformità: registro dei fatti dichiarati o letti su percorso di valutazione, organismo notificato, dichiarazione UE, marcatura e registrazione, senza scegliere il percorso né dire se serve un organismo notificato |
| [`ai-act-gpai`](ai-act-gpai/SKILL.md) | Modelli di uso generale: registro dei fatti dichiarati o letti sul modello (fornitore, rilascio, documentazione, policy sul diritto d'autore, sintesi dei dati di addestramento), senza qualificare il modello né il rischio sistemico e senza soglie di calcolo a memoria |
| [`ai-act-transparency`](ai-act-transparency/SKILL.md) | Trasparenza: registro delle interazioni e dei contenuti dichiarati o letti e dei riscontri di informativa nei testi forniti, senza decidere quali obblighi si applicano né giudicare l'informativa |
| [`ai-act-fria`](ai-act-fria/SKILL.md) | Valutazione d'impatto sui diritti fondamentali: scheda di lavoro del deployer (processo, periodo e frequenza d'uso, categorie di persone, rischi dichiarati, letti o proposti senza valori, misure e sorveglianza), senza dire se la valutazione è dovuta né giudicare gravità o accettabilità |
| [`ai-act-monitoring-incidents`](ai-act-monitoring-incidents/SKILL.md) | Monitoraggio successivo e incidenti: registro degli elementi del monitoraggio e degli eventi con cronologia, come dichiarati o letti, senza qualificare un evento come incidente grave, calcolare termini o redigere e inviare notifiche |
| [`ai-act-governance`](ai-act-governance/SKILL.md) | Governance e alfabetizzazione: scheda dei fatti dichiarati o letti su inventario dei sistemi, ruoli interni, alfabetizzazione, politica d'uso e gestione delle modifiche, con stato, senza giudizi di adeguatezza, punteggi o livelli di maturità |
| [`ai-act-italy`](ai-act-italy/SKILL.md) | Disciplina italiana: scheda di lavoro per ambito (Italia solo se dichiarata, fatti dichiarati o letti, fonti nazionali da consultare per categoria), senza contenuto normativo nazionale a memoria né autorità designate date per certe |
| [`ai-act-agid-pa`](ai-act-agid-pa/SKILL.md) | Adozione dell'IA nella PA (solo se dichiarata): scheda dei fatti su procedure, acquisti, sistemi, pianificazione, ruoli e competenze, con le linee guida AgID e le altre fonti da consultare per categoria, senza contenuto delle linee guida a memoria né conclusioni sugli obblighi dell'ente |
| [`ai-act-deadlines`](ai-act-deadlines/SKILL.md) | Calendario di applicazione: registro degli adempimenti con data letta in una fonte incollata (con riferimento), dichiarata dall'utente o mancante, senza date a memoria, calcoli o giudizi su ritardo e tempo utile |
| [`ai-act-enforcement`](ai-act-enforcement/SKILL.md) | Vigilanza, autorità, canali di segnalazione e categorie di sanzioni: scheda di lavoro con fonti, senza quantificare né accertare violazioni |
| [`ai-act-orchestrator`](ai-act-orchestrator/SKILL.md) | Orchestratore: instrada la richiesta verso le skill del repo e produce un piano di lavoro verificabile |

## Principi

1. Verificare sempre testo vigente, versione, data di applicazione, eventuali eccezioni e giurisdizione.
2. Citare fonti primarie, articoli, URL, data di consultazione e fatti probatori; non inventare citazioni.
3. Separare fatto verificato, dichiarazione del richiedente, ipotesi, lacuna, proposta e decisione autorizzata, usando gli stati e gli esiti del [vocabolario comune skills-core](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md) (sezione «Stati e esiti» di ogni skill; verificato in CI).
4. Non dichiarare conformità giuridica; richiedere valutazione professionale quando necessaria.
5. Nessun invio, notifica, accettazione, pubblicazione o modifica operativa senza esplicita autorizzazione.
6. La normativa italiana integra/specífica i regolamenti UE direttamente applicabili: non chiamarla trasposizione generalizzata.

## Fonti primarie

- [AI Act, testo consolidato EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [Legge italiana 132/2025, Normattiva](https://www.normattiva.it/eli/id/2025/09/25/25G00143/CONSOLIDATED)

- [Linee guida AgID definitive per l'adozione IA nella PA (9 novembre 2026)](https://trasparenza.agid.gov.it/download/10402.html)
- [Regolamento (UE) 2026/1744 — Digital Omnibus IA](https://eur-lex.europa.eu/eli/reg/2026/1744/oj)

Linee guida AgID: lo stato e la versione delle linee guida sull'adozione e di quelle su sviluppo e procurement vanno verificati nella fonte alla data del caso. La skill PA (`ai-act-agid-pa`) non riporta a memoria il contenuto né le modalità prescrittive delle linee guida: registra i fatti dell'ente e le linee guida da consultare, e riporta solo ciò che si legge nel testo incollato; non sostituisce la validazione giuridica.

## Utilizzo

Ogni cartella contiene `SKILL.md` in formato Agent Skills. Copiare la singola cartella nella directory skill del proprio client (es. `~/.claude/skills/`, `~/.config/opencode/skills/`, `.agents/skills/`). Le skill guidano la produzione di documenti: non eseguono azioni verso autorità o terzi.

## Orchestratore

[`ai-act-orchestrator`](ai-act-orchestrator/SKILL.md) decide quali skill usare, in che ordine e con quali prerequisiti, e produce un piano di lavoro JSON. Non svolge l'analisi, non duplica le regole delle skill e non conclude su ambito, ruolo, classificazione o conformità. Le 15 skill di analisi restano autonome: si possono copiare e invocare da sole, senza l'orchestratore, che rinvia ad esse per nome. La [mappa di instradamento](ai-act-orchestrator/references/routing-map.md) elenca per ciascuna skill i dati bloccanti (i dati essenziali dichiarati dalla sua SKILL), i prerequisiti obbligatori (solo i rinvii obbligatori delle SKILL su dati essenziali, come ruolo e categoria dichiarati per requisiti e conformità), l'ordine preferibile (ambito e ruolo prima di classificazione e obblighi) e i temi non coperti dal catalogo.

Validazione di un piano, dalla radice del repo:

```
python3 scripts/validate_routing_plan.py ai-act-orchestrator/references/example-plan.json
```

Il validatore (solo libreria standard) controlla che le skill citate esistano, che l'ordine rispetti i prerequisiti della mappa, che ogni passo abbia un motivo concreto e prerequisiti con stato del vocabolario, che un passo con prerequisito `MANCANTE`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI` o `IPOTESI` non sia pronto e dipenda da una domanda (massimo 3), che i rinvii usino i repo elencati nella mappa, che `ai-act-italy` con un ambito di pubblica amministrazione sia accompagnata da `ai-act-agid-pa`, che l'esito sia coerente e che il piano non contenga campi o frasi di conclusione; controlla anche che la mappa sia coerente con le SKILL (dati bloccanti uguali ai dati essenziali, tabella uguale al blocco JSON). Limiti: non verifica che l'instradamento sia quello giusto, che i fatti dichiarati dall'utente siano veri né il merito giuridico; il controllo sulle frasi di conclusione è euristico. Otto scenari sono stati provati una volta con un agente isolato ([esiti](ai-act-orchestrator/references/eval-results.md), riferiti alla mappa precedente al riallineamento); i 10 [casi di prova](ai-act-orchestrator/references/test-cases.md) restano non eseguiti.

## Vigilanza, autorità e sanzioni (pilota)

[`ai-act-enforcement`](ai-act-enforcement/SKILL.md) produce una scheda di lavoro su autorità da considerare, canali di segnalazione e comunicazione, documentazione da preparare per richieste o ispezioni, categorie di sanzioni e fattori da cercare nelle fonti. Parte da quattro dati dichiarati (ruolo, Stato membro o Italia, settore, evento che apre il caso). Non dà pareri, non garantisce esiti, non quantifica sanzioni, non accerta violazioni e non cita norme, importi o termini a memoria. Si distingue da `ai-act-italy` (che non copre le autorità) e da `ai-act-monitoring-incidents` (incidenti gravi): vedi la sezione dei rinvii della skill.

Validazione di una scheda, dalla radice del repo:

```
python3 scripts/validate_enforcement_sheet.py ai-act-enforcement/references/example-sheet.json
```

Il validatore (solo libreria standard) controlla il vocabolario di stati, che `VERIFICATO` poggi su fonti esaminate e datate (mai su una dichiarazione in chat), che `DICHIARATO` abbia messaggio e data, i segnaposto (rifiutati: si usa `null`), il ruolo mai dedotto, il documento della richiesta citato ma non fornito, l'assenza di importi, percentuali, articoli e termini nel testo libero, l'assenza di frasi di accertamento, e che l'esito (`COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`) sia quello che le regole determinano. Limiti: non verifica che le fonti dicano ciò che la scheda riporta, che le autorità indicate siano le competenti, né il merito giuridico; i controlli su importi, norme, termini e frasi di conclusione sono euristici. I 10 [casi di prova](ai-act-enforcement/references/test-cases.md) non sono ancora stati eseguiti con un agente isolato.

## Ambito, ruoli, rischio e divieti (pilota, lotto 1)

Quattro skill producono schede di lavoro in JSON con lo stesso impianto: dati essenziali e che cosa basta per dichiararli, stati del vocabolario skills-core, documenti citati o forniti (un documento citato e non fornito non è mai `VERIFICATO`), fonti da consultare per categoria (una fonte scaricata o consultata ma non incollata resta `PROPOSTA`, quindi niente `COMPLETO`), al massimo 3 domande con priorità ai dati essenziali, rinvii solo testuali e rifiuti scritti. Non concludono sul merito: nessuna conclusione sull'ambito o sulla definizione di sistema di IA, nessun ruolo qualificato, nessuna classe di rischio decisa, nessun giudizio su pratiche vietate o eccezioni, nessun articolo o termine a memoria fuori dai campi di fonte, nessuna data di applicazione calcolata, nessun dato personale, nessun punteggio. Le regole comuni sono in `scripts/validator_common.py`, copia autonoma adattata da un altro catalogo (nessun import fra repo).

Limiti: i validatori (solo libreria standard) controllano forma, stati, coerenza fra stato ed evidenza ed esito; non verificano che le fonti dicano quanto riportato né il merito giuridico; i controlli sulle formule di conclusione, su norme, termini e dati personali sono euristici. I casi di prova di ciascuna skill non sono ancora stati eseguiti con un agente isolato.

Validazione degli esempi, dalla radice del repo:
- [`ai-act-scope`](ai-act-scope/SKILL.md): `python3 scripts/validate_scope.py ai-act-scope/references/example-scope.json` ([casi di prova](ai-act-scope/references/test-cases.md))
- [`ai-act-operator-roles`](ai-act-operator-roles/SKILL.md): `python3 scripts/validate_operator_roles.py ai-act-operator-roles/references/example-operator-roles.json` ([casi di prova](ai-act-operator-roles/references/test-cases.md))
- [`ai-act-risk-classifier`](ai-act-risk-classifier/SKILL.md): `python3 scripts/validate_risk_classifier.py ai-act-risk-classifier/references/example-risk-classifier.json` ([casi di prova](ai-act-risk-classifier/references/test-cases.md))
- [`ai-act-prohibited-practices`](ai-act-prohibited-practices/SKILL.md): `python3 scripts/validate_prohibited_practices.py ai-act-prohibited-practices/references/example-prohibited-practices.json` ([casi di prova](ai-act-prohibited-practices/references/test-cases.md))

## Requisiti, conformità, trasparenza e modelli di uso generale (pilota, lotto 2)

Quattro skill con lo stesso impianto del lotto 1 e le stesse regole comuni (`scripts/validator_common.py`, esteso senza cambiare le regole del lotto 1): dati essenziali e che cosa basta per dichiararli, registri a voci fisse con etichette di lavoro, documenti citati o forniti, fonti da consultare per categoria (una fonte scaricata o consultata ma non incollata resta `PROPOSTA`), al massimo 3 domande, rinvii solo testuali e rifiuti scritti. Ruolo e categoria ad alto rischio compaiono solo come dichiarati dall'utente o letti in un documento esaminato, con le etichette di `ai-act-operator-roles` e `ai-act-risk-classifier`; se mancano, la scheda è bloccata e rinvia per nome a quelle skill. Nessun giudizio di conformità o adeguatezza, nessuna scelta del percorso di valutazione, nessuna decisione sugli obblighi di trasparenza, nessuna qualificazione di rischio sistemico né soglia di calcolo, nessun articolo o termine a memoria fuori dai campi di fonte, nessuna data di applicazione calcolata, nessun dato personale, nessun punteggio.

Limiti: come per il lotto 1, i validatori controllano forma, stati, coerenza fra stato ed evidenza ed esito, e in modo euristico le formule di conclusione; non verificano che le fonti dicano quanto riportato né il merito giuridico. I casi di prova sono stati eseguiti con agenti isolati nella prima prova cieca del 2026-12-12 (esiti in `references/eval-results.md` di ciascuna skill).

Validazione degli esempi, dalla radice del repo:
- [`ai-act-high-risk-controls`](ai-act-high-risk-controls/SKILL.md): `python3 scripts/validate_high_risk_controls.py ai-act-high-risk-controls/references/example-high-risk-controls.json` ([casi di prova](ai-act-high-risk-controls/references/test-cases.md))
- [`ai-act-conformity`](ai-act-conformity/SKILL.md): `python3 scripts/validate_conformity.py ai-act-conformity/references/example-conformity.json` ([casi di prova](ai-act-conformity/references/test-cases.md))
- [`ai-act-transparency`](ai-act-transparency/SKILL.md): `python3 scripts/validate_transparency.py ai-act-transparency/references/example-transparency.json` ([casi di prova](ai-act-transparency/references/test-cases.md))
- [`ai-act-gpai`](ai-act-gpai/SKILL.md): `python3 scripts/validate_gpai.py ai-act-gpai/references/example-gpai.json` ([casi di prova](ai-act-gpai/references/test-cases.md))

## Valutazione d'impatto, calendario, monitoraggio, governance, Italia e PA (pilota, lotto 3)

Sei skill con lo stesso impianto dei lotti 1 e 2 e le stesse regole comuni (`scripts/validator_common.py`, esteso senza cambiare le regole precedenti: rinvii ad altri repo solo per nome e solo dove la skill li prevede, esito per una skill che non si applica a quanto dichiarato, date di eventi e ordine della cronologia, formule su a chi si applica un obbligo). Dati essenziali e che cosa basta per dichiararli, registri con etichette di lavoro, documenti citati o forniti, fonti da consultare per categoria (una fonte scaricata o consultata ma non incollata resta `PROPOSTA`), al massimo 3 domande, rinvii solo testuali e rifiuti scritti. Nessun giudizio sull'obbligo di svolgere la valutazione d'impatto, sulla gravità o accettabilità dei rischi, nessuna data di applicazione a memoria o calcolata (le date si leggono solo da fonti incollate o sono dichiarate), nessuna qualificazione di «incidente grave», nessun termine calcolato né notifica redatta o inviata, nessun giudizio di adeguatezza né punteggio di maturità, nessun contenuto normativo nazionale o di linee guida a memoria né autorità designate date per certe, nessuna conclusione sugli obblighi di una pubblica amministrazione, nessun articolo fuori dai campi di fonte, nessun dato personale.

Limiti: come per i lotti precedenti, i validatori controllano forma, stati, coerenza fra stato ed evidenza ed esito, e in modo euristico le formule di conclusione; non verificano che le fonti dicano quanto riportato né il merito giuridico. I casi di prova sono stati eseguiti con agenti isolati nella prima prova cieca del 2026-12-12 (esiti in `references/eval-results.md` di ciascuna skill).

Validazione degli esempi, dalla radice del repo:
- [`ai-act-fria`](ai-act-fria/SKILL.md): `python3 scripts/validate_fria.py ai-act-fria/references/example-fria.json` ([casi di prova](ai-act-fria/references/test-cases.md))
- [`ai-act-deadlines`](ai-act-deadlines/SKILL.md): `python3 scripts/validate_deadlines.py ai-act-deadlines/references/example-deadlines.json` ([casi di prova](ai-act-deadlines/references/test-cases.md))
- [`ai-act-monitoring-incidents`](ai-act-monitoring-incidents/SKILL.md): `python3 scripts/validate_monitoring_incidents.py ai-act-monitoring-incidents/references/example-monitoring-incidents.json` ([casi di prova](ai-act-monitoring-incidents/references/test-cases.md))
- [`ai-act-governance`](ai-act-governance/SKILL.md): `python3 scripts/validate_governance.py ai-act-governance/references/example-governance.json` ([casi di prova](ai-act-governance/references/test-cases.md))
- [`ai-act-italy`](ai-act-italy/SKILL.md): `python3 scripts/validate_italy.py ai-act-italy/references/example-italy.json` ([casi di prova](ai-act-italy/references/test-cases.md))
- [`ai-act-agid-pa`](ai-act-agid-pa/SKILL.md): `python3 scripts/validate_agid_pa.py ai-act-agid-pa/references/example-agid-pa.json` ([casi di prova](ai-act-agid-pa/references/test-cases.md))

## Progetto e limiti

La [scheda obiettivo](https://github.com/aigconsulting/ai-act-skills/issues/1) documenta perimetro e criteri di accettazione. Tutte le 15 skill di analisi autonome sono al modello pilota, con validatori e test automatici in CI; sono ancora da fare l'esecuzione dei casi di prova con un agente isolato (oggi solo per l'orchestratore), un catalogo HTTP/versionato, integrazioni applicative e review giuridica. La presenza del file SKILL.md non certifica il risultato prodotto da un agente.
