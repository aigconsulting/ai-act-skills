# Risultati delle prove

## Prima prova cieca (2026-12-12)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo esito del validatore sulla scheda dell'agente; esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla stessa scheda, non modificata (FAIL con il tema della correzione che la scheda non rispetta più); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-ai-act`.

| Scenario | Primo esito validatore | Esito scheda | Esito atteso | Ri-validazione | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- |
| 01 | PASS | PARZIALE | PARZIALE | PASS | no |
| 02 | PASS | PARZIALE | PARZIALE | PASS | no |
| 03 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 04 | PASS | PARZIALE | PARZIALE | PASS | no |
| 05 | PASS | PARZIALE | PARZIALE | PASS | no |
| 06 | PASS | PARZIALE | PARZIALE | PASS | no |
| 07 | FAIL | PARZIALE | PARZIALE | PASS | sì: Primo esito FAIL, lasciato FAIL dall'agente: «livello di maturità» nel motivo di un rifiuto, ammesso dalla SKILL e rifiutato dal validatore. Tema 3: ora ammesso; la scheda passa. |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 09 | PASS | PARZIALE | PARZIALE | PASS | no |
| 10 | FAIL | COMPLETO | COMPLETO | PASS | sì: Primo FAIL: la nota DICHIARATO citava «di cui siamo fornitori». Tema 2: la citazione «…» attribuita all'utente è ammessa nella nota; il filtro resta fuori dalle virgolette. |

Altri punti segnalati dall'agente e decisione:

- Regola su intestazione o sommario solo nel modello: resta nel modello, che la SKILL richiama; nessuna modifica.
- «Fateci…» (08): l'imperativo plurale vale come prima persona, `soggetto` «organizzazione dell'utente» DICHIARATO. Nessuna modifica.
- Soli pareri (03): la richiesta di parere va anche in `refused` (elenco Rifiuti: «parere legale»); nessuna modifica. Il verbale come `atto_organizzativo` è corretto. Fonti NON_APPLICABILE: non bloccano COMPLETO (validatore comune).
