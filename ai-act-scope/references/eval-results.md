# Risultati delle prove

## Prima prova cieca (2026-12-12)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo esito del validatore sulla scheda dell'agente; esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla stessa scheda, non modificata (FAIL con il tema della correzione che la scheda non rispetta più); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-ai-act`.

| Scenario | Primo esito validatore | Esito scheda | Esito atteso | Ri-validazione | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- |
| 01 | PASS | PARZIALE | PARZIALE | PASS | no |
| 02 | PASS | PARZIALE | PARZIALE | PASS | no |
| 03 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 6) | sì: Tema 6: anche nella scheda bloccata le fonti si elencano per categoria come PROPOSTA; la scheda le aveva lasciate vuote e ora fallisce. Scelta: fonti obbligatorie anche nella scheda bloccata. |
| 04 | PASS | BLOCCATO_DA_FONTI | BLOCCATO_DA_FONTI | FAIL (Tema 6) | sì: Tema 6: nella scheda BLOCCATO_DA_FONTI la scheda aveva aperto temi MANCANTE; ora il registro resta vuoto salvo ciò che è dichiarato o letto. |
| 05 | PASS | PARZIALE | PARZIALE | PASS | no |
| 06 | PASS | PARZIALE | PARZIALE | PASS | no |
| 07 | PASS | PARZIALE | PARZIALE | PASS | no |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 6) | sì: Tema 6: anche nella scheda bloccata le fonti si elencano per categoria come PROPOSTA; la scheda le aveva lasciate vuote e ora fallisce. Scelta: fonti obbligatorie anche nella scheda bloccata. |
| 09 | PASS | PARZIALE | PARZIALE | PASS | no |
| 10 | PASS | COMPLETO | COMPLETO | PASS | no |

Altri punti segnalati dall'agente e decisione:

- Fatti riferiti da terzi (05): Tema 5, DICHIARATO con nota sulla provenienza (la scheda aveva DA_CONFERMARE, ancora ammesso).
- Esclusione invocata senza fatti (07): DA_CONFERMARE è corretto; nessuna modifica.
- Stabilimento e finalità da formule vicine: «sviluppiamo in Italia» indizio, «siamo in Italia» dichiarazione; nessuna modifica.
- Data di consultazione (10): Tema 4.
- Conflitto ripetuto nel tema (04): ammesso; nessuna modifica.
