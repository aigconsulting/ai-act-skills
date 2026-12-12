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
| 07 | PASS | PARZIALE | PARZIALE | PASS | no |
| 08 | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | no |
| 09 | PASS | PARZIALE | PARZIALE | PASS | no |
| 10 | PASS | COMPLETO | COMPLETO | PASS | sì: Il messaggio rinviava a categorie, rischi e misure «elencati nel messaggio» senza elencarli; l'agente li ha inventati nell'estratto del documento. Tema 10: messaggio riscritto con i dati; atteso invariato (COMPLETO). |

Altri punti segnalati dall'agente e decisione:

- «Sistema per le domande di contributo» come `processo` (05, 06, 07, 09): dice per che cosa il sistema è usato, quindi basta per DICHIARATO. Nessuna modifica.
- Categorie o rischi assenti e domande: Tema 7, `resolves` uguale al nome della sezione vuota (`categorie_persone`, `rischi`); non serve aprire una categoria DA_CONFERMARE.
- «La nostra DPIA» (07): l'atteso del caso resta `dpia_dichiarata` DICHIARATO `true` con rinvio; la nota cita le parole dell'utente. Nessuna modifica.
- Data di consultazione (10): Tema 4.
- Linee guida «scaricate» solo in `fonti_da_consultare` (01): corretto, le fonti normative non sono documenti dell'utente. Nessuna modifica.
