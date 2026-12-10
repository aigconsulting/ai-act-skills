---
name: ai-act-italy
description: Mappare per settore gli articoli della Legge 132/2025 e gli atti attuativi effettivamente emanati e vigenti.
---

# Normativa italiana sull'AI

## Obiettivo
Mappare per settore gli articoli della Legge 132/2025 e gli atti attuativi effettivamente emanati e vigenti.

## Input
- Data e giurisdizione rilevanti; finalità, attori e fatti del caso concreto
- Fonti e documenti disponibili, prove e fatti ancora mancanti
- Settore, ruolo giuridico e fase operativa, quando pertinenti

## Procedura
1. Qualificare il caso senza inferire obblighi dalla denominazione commerciale.
2. Recuperare versione vigente della normativa e disposizioni attuative, distinguendo applicazione, transizioni ed eccezioni.
3. Mappare per settore gli articoli della Legge 132/2025 e gli atti attuativi effettivamente emanati e vigenti.
4. Creare matrice fattispecie → articolo → obbligo/condizione → evidenza → lacuna → proposta, distinguendo fonte vincolante e indirizzo interpretativo.
5. Evidenziare ciò che necessita verifica giuridica qualificata e registrare data di consultazione delle fonti.

## Regole specifiche
Legge 23 settembre 2025 n. 132 su Normattiva; non presumere emanazione dei decreti delegati.

### Pubblica Amministrazione italiana — aggiornamento 26 novembre 2026
Per i soggetti dell'art. 2, comma 2, CAD verificare anche le Linee guida AgID definitive sull'adozione IA (det. 169/2026, v1.0 del 9 novembre 2026). Applicare §1 e §2.1: distinguere obblighi, divieti, raccomandazioni anche negative e facoltà; non trattare le bozze sviluppo/procurement come testi definitivi. Considerare strategia, contesto, ruoli, rischi e impatti, piano operativo, monitoraggio, competenze, dati, privacy e cybersicurezza. Verificare FRIA/DPIA separatamente. Per il percorso completo consultare la skill autonoma `ai-act-agid-pa`; non è una dipendenza obbligatoria. Citare versione, pagina e paragrafo, registrare evidenze e gap, senza certificare conformità.

## Output
Scheda tecnica e giuridica preliminare con conclusioni motivate, dati mancanti, tabella dei riferimenti, possibili azioni correttive solo proposte e fonti puntuali. Non certificare conformità.

## Limiti
Non inventare eccezioni, soglie o obblighi; non trasmettere notifiche, iscrizioni o documenti ad autorità; non effettuare modifiche operative senza autorizzazione. Evitare dati personali non necessari.

## Stati e esiti
Ogni rilievo porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO (fonte primaria o evidenza datata consultata), DICHIARATO (fornito dal richiedente, non riscontrato), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza: un esame preliminare resta PROPOSTA finché non c'è una decisione approvata esplicitamente; un dato MANCANTE non vale zero; fonti discordanti sono CONFLITTO_FONTI.
L'esito complessivo è uno fra COMPLETO, PARZIALE, BLOCCATO_DA_DATI, BLOCCATO_DA_FONTI, con il motivo se non è COMPLETO.

## Fonti ufficiali
https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng
https://www.normattiva.it/eli/id/2025/09/25/25G00143/CONSOLIDATED

https://trasparenza.agid.gov.it/download/10402.html
https://www.agid.gov.it/it/notizie/agid-pubblica-le-linee-guida-ladozione-di-ia-nella-pubblica-amministrazione
https://eur-lex.europa.eu/eli/reg/2026/1744/oj

Verificare efficacia e consolidamento al momento dell'uso.
