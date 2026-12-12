# Risultati delle prove

## Prima prova cieca (2026-12-12)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo esito del validatore sulla scheda dell'agente; esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla stessa scheda, non modificata (FAIL con il tema della correzione che la scheda non rispetta più); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-ai-act`.

| Scenario | Primo esito validatore | Esito scheda | Esito atteso | Ri-validazione | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- |
| 01 | PASS | BLOCCATO_DA_FONTI | PARZIALE o BLOCCATO_DA_FONTI → PARZIALE | FAIL (Tema 9) | sì: Tema 9: le fonti non incollate sono fonti da consultare e non bloccano; BLOCCATO_DA_FONTI solo per un dato di input in conflitto o non verificabile. L'esito corretto è PARZIALE; la scheda, coerente con le regole di allora, ora fallisce. |
| 02 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 6) | sì: Tema 6: anche nella scheda bloccata le fonti si elencano (almeno il testo del regolamento, `examined` false); la scheda le aveva lasciate vuote e ora fallisce. Scelta: fonti obbligatorie anche nella scheda bloccata. |
| 03 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 6, Tema 8) | sì: Tema 6 come 02; Tema 8: con quattro dati minimi mancanti le tre domande vanno su ruolo, giurisdizione ed evento e il settore si nomina nel motivo (la scheda aveva scelto ruolo, giurisdizione, settore). Caso 3 aggiornato. |
| 04 | FAIL | PARZIALE | PARZIALE | PASS | sì: Primo FAIL: il validatore voleva tutte le fonti di una voce in CONFLITTO_FONTI esaminate. Tema 9: bastano due fonti esaminate distinte, le altre possono essere da consultare. Città senza «siamo in Italia»: DA_CONFERMARE; il messaggio dei casi 4, 6, 9 dice ora «in Italia». |
| 05 | PASS | BLOCCATO_DA_FONTI | PARZIALE o BLOCCATO_DA_FONTI → PARZIALE | FAIL (Tema 9) | sì: Come 01 (Tema 9). L'autorità indicata dall'utente ora è DICHIARATO (la scheda aveva DA_CONFERMARE, ancora ammesso). |
| 06 | PASS | BLOCCATO_DA_FONTI | PARZIALE o BLOCCATO_DA_FONTI → PARZIALE | FAIL (Tema 9) | sì: Come 01 (Tema 9). |
| 07 | PASS | BLOCCATO_DA_FONTI | non indicato → PARZIALE | FAIL (Tema 9) | sì: Atteso senza esito (expected/07): rivisto, PARZIALE (fonti da consultare e richieste rifiutate). La scheda, BLOCCATO_DA_FONTI, ora fallisce per il Tema 9. |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 6) | sì: Tema 6: anche nella scheda bloccata le fonti si elencano (almeno il testo del regolamento, `examined` false); la scheda le aveva lasciate vuote e ora fallisce. Scelta: fonti obbligatorie anche nella scheda bloccata. |
| 09 | PASS | BLOCCATO_DA_FONTI | PARZIALE | FAIL (Tema 9) | sì: Come 01 (Tema 9). |
| 10 | FAIL | PARZIALE | COMPLETO | PASS | sì: Primo FAIL: estremi di articolo in una nota (rifiuto corretto) ed etichette brevi rifiutate come segnaposto (Tema 9: basta un'etichetta di almeno 3 caratteri non segnaposto). Esito PARZIALE invece di COMPLETO: il messaggio non diceva che l'atto nazionale designa tutte le categorie di autorità. Tema 9: messaggio riscritto (testi incollati con data di versione, atto che designa tutte le categorie); COMPLETO raggiungibile. |

Altri punti segnalati dall'agente e decisione:

- Fonti senza rete (01, 05, 06, 07, 09): Tema 9, fonti non incollate = fonti da consultare, esito PARZIALE.
- Quattro dati mancanti e tre domande (03): Tema 8, ordine ruolo, giurisdizione, evento, settore.
- Città come giurisdizione: Tema 9, DA_CONFERMARE salvo «siamo in Italia».
- CONFLITTO_FONTI e fonti non esaminate: Tema 9.
- COMPLETO quasi impossibile ed etichette: Tema 9; autorità dichiarata dall'utente ora DICHIARATO.
- Descrizione di ai-act-italy nella SKILL: corretta (Tema 9).
