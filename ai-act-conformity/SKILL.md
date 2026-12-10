---
name: ai-act-conformity
description: Organizzare documentazione tecnica, QMS, valutazione applicabile, dichiarazione UE, marcatura, registrazione e obblighi prima dell'immissione.
---

# Valutazione della conformità

## Competenza e criterio di attivazione
Organizzare documentazione tecnica, QMS, valutazione applicabile, dichiarazione UE, marcatura, registrazione e obblighi prima dell'immissione. Attivare quando viene richiesta questa specifica analisi per AI Act; non sostituire altre skill su temi distinti.

## Input necessari
Categoria del sistema, normativa settoriale, procedure e documenti disponibili. Chiedere soltanto dati essenziali mancanti; non presumere fatti, ruolo, categoria o giurisdizione.

## Metodo
1. Identificare domanda, destinatario, finalità, giurisdizione e data di riferimento.
2. Recuperare il testo normativo ufficiale vigente alla data, distinguendo fonte vincolante, linee guida e interpretazioni.
3. Organizzare documentazione tecnica, QMS, valutazione applicabile, dichiarazione UE, marcatura, registrazione e obblighi prima dell'immissione. Trattare ogni condizione applicativa, esclusione, deroga ed eventuale regime transitorio separatamente.
4. Mappare ogni affermazione rilevante a un articolo, una prova o una lacuna esplicita; segnalare conflitti tra fonti.
5. Produrre il documento previsto, riportando ciò che è verificato e ciò che richiede conferma umana.

## Regole specifiche
Articoli 16-24, 40-49 e Allegati pertinenti; non rilasciare certificazioni o dichiarazioni.

## Output atteso
Checklist documentale con procedura da verificare e documenti mancanti. Ogni rilievo deve avere: fatto o ipotesi, fonte/articolo, data/versione della fonte, evidenza disponibile, gap e azione solo proposta. Inserire se pertinente una tabella degli obblighi con soggetto responsabile e scadenza verificata.

## Limiti e sicurezza
Non inventare contenuti normativi, valori soglia, basi giuridiche, interpretazioni dell'autorità o certificazioni. Non concludere automaticamente conformità/non conformità; distinguere esame preliminare da decisione legale. Non trattare dati personali reali se non necessari e non avviare notifiche, registrazioni, aggiornamenti di sistemi o altre azioni esterne.

## Stati e esiti
Ogni rilievo porta uno stato del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO (fonte primaria o evidenza datata consultata), DICHIARATO (fornito dal richiedente, non riscontrato), DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, IPOTESI, PROPOSTA, DECISIONE_APPROVATA, MANCANTE, NON_APPLICABILE. Lo stato non si eleva per inferenza: un esame preliminare resta PROPOSTA finché non c'è una decisione approvata esplicitamente; un dato MANCANTE non vale zero; fonti discordanti sono CONFLITTO_FONTI.
L'esito complessivo è uno fra COMPLETO, PARZIALE, BLOCCATO_DA_DATI, BLOCCATO_DA_FONTI, con il motivo se non è COMPLETO.

## Fonti ufficiali di partenza
- [AI Act, testo consolidato EUR-Lex](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [Legge italiana 132/2025, Normattiva](https://www.normattiva.it/eli/id/2025/09/25/25G00143/CONSOLIDATED)

Le URL sono punti di partenza: verificare consolidamento, aggiornamenti e decorrenza al momento dell'uso.
