# Risultati delle prove

## Prima prova cieca (2026-12-12)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo esito del validatore sulla scheda dell'agente; esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla stessa scheda, non modificata (FAIL con il tema della correzione che la scheda non rispetta più); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-ai-act`.

| Scenario | Primo esito validatore | Esito scheda | Esito atteso | Ri-validazione | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- |
| 01 | PASS | PARZIALE | PARZIALE | PASS | no |
| 02 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 03 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 04 | PASS | PARZIALE | PARZIALE | PASS | no |
| 05 | PASS | PARZIALE | PARZIALE | PASS | no |
| 06 | PASS | PARZIALE | PARZIALE | PASS | no |
| 07 | PASS | PARZIALE | PARZIALE | PASS | no |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 09 | PASS | PARZIALE | PARZIALE | PASS | no |
| 10 | PASS | COMPLETO | COMPLETO | PASS | no |

Altri punti segnalati dall'agente e decisione:

- Data senza anno (05): `data_ora` null e `quando_dichiarato`, senza inferire l'anno; scelta corretta.
- Data di consultazione: Tema 4.
- Fonte NON_APPLICABILE e COMPLETO: una fonte NON_APPLICABILE non blocca COMPLETO (validatore comune); nessuna modifica.
- Schede bloccate (02): Tema 6. Domande senza evento (07): Tema 7, `resolves` uguale a `eventi`.
