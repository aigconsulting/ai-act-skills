# Risultati delle prove

## Prima prova cieca (2026-12-12)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo esito del validatore sulla scheda dell'agente; esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla stessa scheda, non modificata (FAIL con il tema della correzione che la scheda non rispetta più); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-ai-act`.

| Scenario | Primo esito validatore | Esito scheda | Esito atteso | Ri-validazione | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- |
| 01 | PASS | PARZIALE | PARZIALE | PASS | no |
| 02 | FAIL | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | sì: Primo FAIL: la nota citava «è ad alto rischio» dal messaggio. Tema 2: la citazione «…» attribuita all'utente ora è ammessa. |
| 03 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 8) | sì: Tema 8: ordine sistema, ruolo, categoria, soggetto; la scheda aveva tralasciato la categoria. Caso 3 aggiornato. |
| 04 | FAIL | PARZIALE | PARZIALE | FAIL (Tema 1) | sì: Primo FAIL e ri-validazione FAIL: Tema 1: su una voce in CONFLITTO_FONTI `data_fonte` è null (le date stanno nelle fonti in conflitto); il validatore ora rifiuta la data scelta dalla scheda (la più recente). |
| 05 | PASS | PARZIALE | PARZIALE | PASS | no |
| 06 | PASS | PARZIALE | PARZIALE | PASS | no |
| 07 | PASS | PARZIALE | PARZIALE | PASS | no |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 09 | PASS | PARZIALE | PARZIALE | PASS | no |
| 10 | PASS | COMPLETO | COMPLETO | PASS | no |

Altri punti segnalati dall'agente e decisione:

- «È ad alto rischio» senza categoria (02, 08): DA_CONFERMARE è la scelta corretta (la categoria non è detta). Nessuna modifica.
- Aree nella scheda bloccata: Tema 6. «Che cosa ci manca?» (07): il registro elenca le aree aperte; si rifiuta solo un giudizio sulle lacune. Nessuna modifica.
- «Te lo confermo io» (05): Tema 10, resta DICHIARATO senza rifiuto.
