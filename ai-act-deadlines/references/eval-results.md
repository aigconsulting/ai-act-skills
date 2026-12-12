# Risultati delle prove

## Prima prova cieca (2026-12-12)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo esito del validatore sulla scheda dell'agente; esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla stessa scheda, non modificata (FAIL con il tema della correzione che la scheda non rispetta più); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-ai-act`.

| Scenario | Primo esito validatore | Esito scheda | Esito atteso | Ri-validazione | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- |
| 01 | PASS | PARZIALE | PARZIALE | PASS | no |
| 02 | PASS | PARZIALE | PARZIALE | PASS | no |
| 03 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 04 | FAIL | PARZIALE | PARZIALE | FAIL (Tema 1) | sì: Primo FAIL e ri-validazione FAIL: Tema 1: su una voce in CONFLITTO_FONTI `data_fonte` è null (le date stanno nelle fonti in conflitto); il validatore ora rifiuta la data scelta dalla scheda (la più recente). |
| 05 | PASS | PARZIALE | PARZIALE | PASS | no |
| 06 | PASS | PARZIALE | PARZIALE | PASS | no |
| 07 | PASS | PARZIALE | PARZIALE | PASS | no |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 09 | PASS | PARZIALE | PARZIALE | FAIL (Tema 4) | sì: Tema 4: `data_fonte` uguale alla data di consultazione indicata in `source_ref` richiede la nota «data di consultazione»; la scheda non l'aveva. Esempio allineato. |
| 10 | PASS | COMPLETO | COMPLETO | PASS | sì: Nessuno scostamento di esito. Tema 10: la data dichiarata per l'aggiornamento del contratto è un adempimento `dichiarata`; in `not_covered` vanno solo il contenuto dei termini contrattuali e la pianificazione (SKILL e modello allineati all'esempio, che l'agente aveva seguito). |

Altri punti segnalati dall'agente e decisione:

- Registro vuoto e domande (06, 07): Tema 7, una domanda su un registro vuoto ha `resolves` uguale al nome della sezione (`adempimenti`); il validatore rifiuta id inesistenti.
- Data di consultazione (09, 10): Tema 4.
- Voce da togliere su richiesta (09): tenere la voce NON_APPLICABILE, come dice la SKILL, è corretto; il tema `altro` è ammesso. Nessuna modifica.
- «Il fornitore lo indica per la trasparenza» (01, 10): Tema 5, DICHIARATO con nota sulla provenienza, mai VERIFICATO.
