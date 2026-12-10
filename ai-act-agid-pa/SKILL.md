---
name: ai-act-agid-pa
description: Valutare applicabilità e attuazione delle Linee guida AgID definitive per l'adozione di IA nella PA, con strategia, rischi, impatti, controlli, evidenze e riesame.
---

# Adozione IA nella PA — Linee guida AgID

## Obiettivo
Supportare i soggetti dell'art. 2, comma 2, CAD nella ricognizione documentale e nella predisposizione di una strategia di adozione dell'IA. Baseline: Linee guida AgID definitive v1.0 del 9 novembre 2026 (determinazione n. 169/2026). Verificare la versione in vigore alla data del caso, il testo consolidato dell'AI Act e la disciplina italiana. Non certificare conformità.

## Input
- Data di riferimento, soggetto giuridico, competenze, contesto organizzativo, processi, servizi, obiettivi, eventuale PIAO e atti esistenti.
- Inventario di sistemi/modelli IA, finalità, ruolo dell'ente per ciascun sistema, fornitori, fase del ciclo di vita, dati e destinatari.
- Evidenze: atti, policy, valutazioni, registri, contratti, formazione, monitoraggio, incidenti e misure di sicurezza. Non richiedere dati personali non necessari.

## Procedura
1. Verificare ambito soggettivo e oggettivo (§1); motivare applicabilità e ruolo ai sensi dell'AI Act. Distinguere adozione, sviluppo e acquisto; verificare separatamente stato e applicabilità delle relative linee guida.
2. Acquisire il PDF ufficiale e ogni strumento pratico pertinente, con data/versione; non attribuire efficacia normativa a una bozza. Per ciascuna prescrizione registrare ID stabile, sezione, pagina, soggetto, condizioni, fonte, formulazione originale, categoria prescrittiva, evidenza attesa.
3. Applicare §2.1: DEVE/DEVONO = obbligo; NON DEVE/DEVONO o NON PUÒ/POSSONO = divieto; DOVREBBE/NON DOVREBBE = raccomandazione, conservando polarità e motivazione di eventuale alternativa; PUÒ/POSSONO/OPZIONALE = facoltà. Non trasformare facoltà in obblighi o raccomandazioni in divieti.
4. Analizzare contesto, obiettivi, strategia, casi d'uso, KPI, governance e piano operativo (§4). Verificare ruolo e attribuzioni di RTD/UTD, DPO e referenti competenti; non presumere l'istituzione di nuove figure. Proporre collegamento al PIAO soltanto quando pertinente.
5. Identificare rischi e impatti, misure e responsabili; valutare separatamente applicabilità FRIA (AI Act art. 27, testo vigente) e DPIA (GDPR art. 35), con motivazione; non presumere che una sostituisca l'altra. Verificare sorveglianza, registrazioni, ciclo di vita e conservazione (§5).
6. Verificare etica, comunicazione, competenze e formazione (§6–8), qualità e governance dei dati (§9), privacy (§10), cybersicurezza (§11); distinguere evidenza assente da non applicabilità. Verificare eventuale conservazione a norma separatamente dallo storage applicativo.
7. Predisporre bozze di strategia, piano, registro rischi e KPI con azione, responsabile proposto, scadenza motivata, fonte, stato e indicatore; riesame PDCA con risultati misurati e azioni correttive. Non inventare dati o attribuire responsabilità in assenza di atti.
8. Restituire gap e priorità per validazione umana, citando versione, pagina e paragrafo. Segnalare modifiche normative, informazioni mancanti e aspetti da sottoporre a verifica professionale.

## Output
Matrice ID → fonte/versione/pagina → soggetto/condizione → categoria → applicabilità motivata → evidenza → stato → gap → azione proposta; scheda del contesto e maturità con criteri espliciti; bozze di strategia e piano operativo; KPI e piano di riesame; decisioni ancora necessarie. Stati distinti: non valutato, applicabile, non applicabile motivato, evidenza parziale, evidenza verificata. Non assegnare conformità per semplice presenza di un documento.

## Casi limite
- Comune senza inventario: esito non valutato, proposta di censimento, nessuna conformità presunta.
- PA con servizio di terzi: verificare ruolo e contratto; non assumere che l'ente sia sempre solo deployer.
- Codice etico facoltativo: distinguere la scelta di adottarlo dai requisiti pertinenti una volta adottato (§6).
- FRIA non applicabile ma trattamento con rischio elevato: valutare DPIA autonomamente.
- Fonte non accessibile o superata: dichiarare limite e non completare artificialmente la matrice.

## Stati e esiti
Ogni rilievo porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO (fonte primaria o evidenza datata consultata), DICHIARATO (fornito dal richiedente, non riscontrato), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza: un esame preliminare resta PROPOSTA finché non c'è una decisione approvata esplicitamente; un dato MANCANTE non vale zero; fonti discordanti sono CONFLITTO_FONTI.
L'esito complessivo è uno fra COMPLETO, PARZIALE, BLOCCATO_DA_DATI, BLOCCATO_DA_FONTI, con il motivo se non è COMPLETO.

## Fonti ufficiali
- https://trasparenza.agid.gov.it/download/10402.html
- https://www.agid.gov.it/it/notizie/agid-pubblica-le-linee-guida-ladozione-di-ia-nella-pubblica-amministrazione
- https://www.agid.gov.it/it/ambiti-intervento/intelligenza-artificiale
- https://eur-lex.europa.eu/eli/reg/2024/1689
- https://eur-lex.europa.eu/eli/reg/2026/1744/oj
- https://www.normattiva.it/eli/id/2025/09/25/25G00143/CONSOLIDATED
- https://eur-lex.europa.eu/eli/reg/2016/679/oj

## Limiti
Nessuna decisione automatica, certificazione, invio, notifica o modifica operativa. Il catalogo atomico completo non è incluso: estrarlo e validarlo sulla fonte primaria. Verificare efficacia, modifiche e atti ulteriori alla data d'uso.
