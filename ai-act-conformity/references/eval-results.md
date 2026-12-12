# Risultati delle prove

## Prima prova cieca (2026-12-12)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo esito del validatore sulla scheda dell'agente; esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla stessa scheda, non modificata (FAIL con il tema della correzione che la scheda non rispetta più); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-ai-act`.

| Scenario | Primo esito validatore | Esito scheda | Esito atteso | Ri-validazione | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- |
| 01 | PASS | PARZIALE | PARZIALE | PASS | no |
| 02 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 03 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 04 | PASS | PARZIALE | PARZIALE | FAIL (Tema 1) | sì: Tema 1: su una voce in CONFLITTO_FONTI `data_fonte` è null (le date stanno nelle fonti in conflitto); il validatore ora rifiuta la data scelta dalla scheda (la più recente). |
| 05 | PASS | PARZIALE | PARZIALE | PASS | no |
| 06 | PASS | PARZIALE | PARZIALE | PASS | no |
| 07 | PASS | PARZIALE | PARZIALE | PASS | no |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 8) | sì: Tema 8: con quattro essenziali aperti e tre domande l'ordine è sistema, ruolo, categoria e il soggetto si nomina nel motivo dell'esito; la scheda aveva tralasciato la categoria. Caso 3 e SKILL indicano ora l'ordine. |
| 09 | PASS | PARZIALE | PARZIALE | PASS | no |
| 10 | PASS | COMPLETO | COMPLETO | PASS | no |

Altri punti segnalati dall'agente e decisione:

- Elemento «non ancora fatto» (01): Tema 10, è DICHIARATO con le parole dell'utente, non NON_APPLICABILE (scritto in SKILL). La scheda era già così.
- Elemento collegato a un conflitto (04): la scelta dell'agente (CONFLITTO_FONTI solo sul percorso, organismo VERIFICATO dal contratto) è coerente: il conflitto si segna dove i documenti divergono. Nessuna modifica.
- Gruppo o soggetto plurale (08): regola invariata (più organizzazioni senza dire quale: DA_CONFERMARE); priorità delle domande: Tema 8.
- «Te lo assicuro» (05): Tema 10, resta DICHIARATO senza rifiuto, salvo richiesta esplicita di segnare VERIFICATO. Dichiarazione UE nominata solo dentro una richiesta di garanzia (07): DA_CONFERMARE è coerente; nessuna modifica.
