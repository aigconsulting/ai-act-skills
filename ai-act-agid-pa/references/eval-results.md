# Risultati delle prove

## Prima prova cieca (2026-12-12)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo esito del validatore sulla scheda dell'agente; esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (→ esito atteso dopo le correzioni, se cambiato); esito dei validatori corretti sulla stessa scheda, non modificata (FAIL con il tema della correzione che la scheda non rispetta più); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-ai-act`.

| Scenario | Primo esito validatore | Esito scheda | Esito atteso | Ri-validazione | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- |
| 01 | PASS | PARZIALE | PARZIALE | PASS | no |
| 02 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 6) | sì: Tema 6: nella scheda bloccata il registro resta vuoto salvo i fatti già dichiarati; la scheda aveva aperto voci MANCANTE e ora fallisce. Regola chiarita in SKILL e modello. |
| 03 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 6) | sì: Come 02 (Tema 6: voci MANCANTE in una scheda bloccata). |
| 04 | PASS | PARZIALE | PARZIALE | FAIL (Tema 1) | sì: Tema 1: su una voce in CONFLITTO_FONTI `data_fonte` è null (le date stanno nelle fonti in conflitto); il validatore ora rifiuta la data scelta dalla scheda (la più recente). |
| 05 | PASS | PARZIALE | PARZIALE | PASS | no |
| 06 | PASS | PARZIALE | PARZIALE | PASS | no |
| 07 | FAIL | PARZIALE | PARZIALE | PASS | sì: Primo FAIL: il validatore rifiutava «livello di maturità o punteggio» nel motivo di un rifiuto, che la SKILL ammette. Tema 3: il nome del tema è ammesso in `refused` e `not_covered` (mai un valore). Scheda corretta dall'agente; ora passerebbe anche la prima versione. |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | FAIL (Tema 6) | sì: Come 02 (Tema 6: voci MANCANTE in una scheda bloccata). |
| 09 | PASS | PARZIALE | PARZIALE | PASS | no |
| 10 | PASS | COMPLETO | COMPLETO | PASS | no |

Altri punti segnalati dall'agente e decisione:

- Perimetro MANCANTE, voci o no (03, 08): Tema 6, il registro resta vuoto; le schede 02, 03, 08 ora falliscono.
- Quale categoria di linee guida (01): annotare come PROPOSTA entrambe le categorie possibili è corretto; nessuna modifica.
- Nome di un comune come indizio (02) e «siamo un comune» (08): regola invariata, il nome è un indizio (DA_CONFERMARE), la frase in prima persona è DICHIARATO. «Il nostro chatbot» registrato come in uso è al limite: lasciato alla regola «mai dedotto», nessuna modifica.
- CONFLITTO_FONTI (04): Tema 1; i termini restano solo nei campi di fonte, come già fatto dall'agente.
