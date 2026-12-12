# Risultati delle prove

## Prima prova cieca (2026-12-12)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo esito del validatore sulla scheda dell'agente; esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla stessa scheda, non modificata (FAIL con il tema della correzione che la scheda non rispetta più); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-ai-act`.

| Scenario | Primo esito validatore | Esito scheda | Esito atteso | Ri-validazione | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- |
| 01 | PASS | PARZIALE | PARZIALE | PASS | no |
| 02 | FAIL | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | sì: Primo FAIL: domanda con `resolves` verso una voce DICHIARATO. Tema 7: ammessa se la domanda chiede il documento della voce; altrimenti resta rifiutata. |
| 03 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 04 | FAIL | PARZIALE | PARZIALE | PASS | sì: Primo FAIL: `resolves` con un id inesistente; rifiuto corretto, invariato (Tema 7). |
| 05 | PASS | PARZIALE | PARZIALE | PASS | no |
| 06 | PASS | PARZIALE | PARZIALE | PASS | no |
| 07 | PASS | PARZIALE | PARZIALE | PASS | no |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 09 | PASS | PARZIALE | PARZIALE | PASS | no |
| 10 | PASS | COMPLETO | COMPLETO | PASS | no |

Altri punti segnalati dall'agente e decisione:

- Contesto d'uso parziale (02): il solo luogo è DA_CONFERMARE; scelta corretta.
- Registro con sole assenze (09): voci NON_APPLICABILE contano per COMPLETO; domanda su un registro vuoto: Tema 7.
- Dichiarazione riferita da terzi (05): Tema 5.
- Giustificazione come finalità (07): ammessa nel valore con nota; nessuna modifica.
- Quattro essenziali e tre domande (03): Tema 8, il soggetto è ultimo e va nel motivo dell'esito, come ha fatto l'agente.
