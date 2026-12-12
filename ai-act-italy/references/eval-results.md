# Risultati delle prove

## Prima prova cieca (2026-12-12)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo esito del validatore sulla scheda dell'agente; esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla stessa scheda, non modificata (FAIL con il tema della correzione che la scheda non rispetta più); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-ai-act`.

| Scenario | Primo esito validatore | Esito scheda | Esito atteso | Ri-validazione | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- |
| 01 | PASS | PARZIALE | PARZIALE | PASS | no |
| 02 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 03 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 04 | FAIL | BLOCCATO_DA_FONTI | BLOCCATO_DA_FONTI | FAIL (Tema 1, Tema 4) | sì: Primo FAIL e ri-validazione FAIL: Tema 1 (`data_fonte` null sulla fonte in conflitto) e Tema 4 (data di consultazione senza nota). |
| 05 | PASS | PARZIALE | PARZIALE | PASS | no |
| 06 | PASS | PARZIALE | PARZIALE | PASS | no |
| 07 | PASS | PARZIALE | PARZIALE | PASS | no |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 09 | PASS | PARZIALE | PARZIALE | PASS | no |
| 10 | PASS | COMPLETO | COMPLETO | PASS | no |

Altri punti segnalati dall'agente e decisione:

- Ambito DICHIARATO o MANCANTE (02, 05): un'attività descritta, anche in breve, è DICHIARATO; il solo settore è MANCANTE. Nessuna modifica.
- Fonti con perimetro bloccato (03, 08): Tema 6, fonti come PROPOSTA.
- «Legge italiana» come oggetto della domanda (03): non è un indizio dello Stato membro; MANCANTE corretto. Nessuna modifica.
- Circolare dell'ordine professionale (06): documento `comunicazione_ricevuta`, non fonte di autorità nazionale; scelta corretta.
