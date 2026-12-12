# Modello di scheda di lavoro: classificazione del rischio

La scheda è un file JSON validato con `python3 scripts/validate_risk_classifier.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale. La scheda non decide alcuna classe di rischio, appartenenza a un allegato o eccezione e non riporta a memoria l'elenco degli ambiti.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `sistema`, `finalita_prevista`, `settore` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `fatti_pertinenti`, `dichiarazioni_categoria` | Elenchi, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Mai VERIFICATO da una dichiarazione in chat. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio).
- Documento esaminato senza data: `data_fonte` null, al massimo DA_CONFERMARE (o NON_VERIFICABILE) con nota.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua. `fonti` è `[]` negli altri stati.

## `fatti_pertinenti[]`
`id`, `categoria`, `fatto` (testo o `null`), più i campi di stato e fonte. Stati: quelli del fatto più NON_APPLICABILE.
- `categoria` (etichette di lavoro): `componente_di_sicurezza_o_prodotto_normato`, `ambito_d_uso`, `persone_interessate`, `effetti_su_decisioni`, `profilazione`, `interazione_con_persone`, `contenuti_generati_o_manipolati`, `capacita_generali_del_modello`, `altro`.
- NON_APPLICABILE: assenza dichiarata esplicitamente dall'utente, `fatto` null, nota che cita il messaggio.

## `dichiarazioni_categoria[]`
`id`, `categoria`, `dichiarazione`, `deroga_dichiarata`, `fatti_ids`, `fonti_ids`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI (mai NON_APPLICABILE, PROPOSTA, IPOTESI).
- `categoria` (etichette di lavoro, non l'elenco normativo): `alto_rischio_componente_o_prodotto`, `alto_rischio_ambito_d_uso`, `trasparenza`, `modello_uso_generale`, `altra`. Nella scheda operativa (esito non BLOCCATO_*) una voce per ciascuna categoria tranne `altra` (facoltativa); una categoria non si ripete.
- `dichiarazione`: `dichiarata_applicabile`, `dichiarata_non_applicabile` o `null`. Valorizzata solo con DICHIARATO (nota che cita il messaggio) o VERIFICATO (letta in un documento esaminato e datato); null negli altri stati.
- `deroga_dichiarata`: `true`, `false` o `null`; non null solo con DICHIARATO o VERIFICATO. La skill non applica eccezioni né deroghe.
- `fatti_ids`: id di `fatti_pertinenti` (anche vuoto). `fonti_ids`: almeno un id di `fonti_da_consultare`.

## `documenti[]`
`id`, `categoria` (`valutazione_interna`, `documentazione_tecnica`, `dichiarazione_del_fornitore`, `istruzioni_per_l_uso`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota.

## `fonti_da_consultare[]`
Una voce per categoria: `testo_regolamento`, `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi`, `normativa_armonizzazione_ue`. Campi: `id`, `categoria`, `descrizione` (senza numeri di articolo o di allegato), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio), `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio) (qui, e solo nei campi di fonte, articoli, allegati e ambiti compaiono come nel testo).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di una voce aperta (anche una categoria MANCANTE); id di un documento citato e non fornito; id di una fonte PROPOSTA. Anche: il nome di un registro vuoto (`fatti_pertinenti`) per chiedere che cosa contiene; l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «giudizio su una pratica vietata» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»; restano vietati consigli, obblighi, garanzie, importi).

## Esito
BLOCCATO_DA_DATI con un fatto essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto (vedi SKILL), COMPLETO se nessuno. COMPLETO non è una classificazione della skill.

## Cosa la scheda non contiene
Nessuna classe di rischio decisa, nessuna appartenenza a un allegato, nessuna eccezione applicata, nessun elenco di ambiti a memoria (tre o più ambiti nello stesso testo sono rifiutati), nessun punteggio o livello di rischio, parere, garanzia, importo, articolo o termine fuori dai campi di fonte, nessun dato personale. Il validatore rifiuta campi come `classificazione`, `livello_rischio`, `rischio`, `esclusione` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-risk-classifier.json`](example-risk-classifier.json).
