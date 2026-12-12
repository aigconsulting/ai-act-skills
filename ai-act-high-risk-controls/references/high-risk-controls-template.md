# Modello di scheda di lavoro: mappa delle evidenze per area di requisito

La scheda è un file JSON validato con `python3 scripts/validate_high_risk_controls.py scheda.json` (dalla radice del repo). Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «non indicato», «n.d.», «TBD», «da definire», «ignoto», «unknown», «-»): il rifiuto dei segnaposto vale per il valore intero del campo. Nessun dato personale. La scheda non giudica conformità o adeguatezza, non assegna priorità né punteggi e non decide categoria di rischio o ruolo.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `request_summary` | Sintesi o citazione della richiesta (qui si può citare la domanda dell'utente così com'è) |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null` |
| `soggetto`, `sistema` | Fatti essenziali (testo o `null`); vedi «che cosa basta» nella SKILL |
| `ruolo_dichiarato` | Fatto essenziale: `fornitore`, `deployer`, `importatore`, `distributore`, `rappresentante_autorizzato` o `null` (come dichiarato o letto) |
| `categoria_dichiarata` | Fatto essenziale: `alto_rischio_componente_o_prodotto`, `alto_rischio_ambito_d_uso` o `null` (come dichiarata o letta) |
| `aree` | Registro, vedi sotto |
| `documenti`, `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti) |

## Fatto
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI.
- DICHIARATO: `examined` false, `data_fonte` null, nota che cita il messaggio e la data. Mai VERIFICATO da una dichiarazione in chat. Le parole dell'utente si citano tra «…», attribuite a lui (l'utente scrive «…»): la citazione non è una conclusione della skill e fuori dalle virgolette valgono i filtri. Un fatto riferito dall'utente come detto da un terzo è DICHIARATO con nota sulla provenienza («riferito dall'utente: il fornitore ha detto…»), mai VERIFICATO.
- VERIFICATO: `examined` true, `source_ref`, `data_fonte` completa (data del documento, non del messaggio).
- Documento esaminato senza data: `data_fonte` null, al massimo DA_CONFERMARE (o NON_VERIFICABILE) con nota.
- MANCANTE: `value` null. DA_CONFERMARE, NON_VERIFICABILE: `value` null e nota.
- CONFLITTO_FONTI: `value` null, nota, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte. La voce in conflitto ha `data_fonte` null (`source_ref` facoltativo): le date stanno nelle `fonti`, ciascuna con la sua. `fonti` è `[]` negli altri stati.
- `categoria_dichiarata` non DICHIARATO né VERIFICATO: rinvio obbligatorio a `ai-act-risk-classifier`. `ruolo_dichiarato` non DICHIARATO né VERIFICATO: rinvio obbligatorio a `ai-act-operator-roles`.

## `aree[]`
`id`, `area`, `evidenza`, `descrizione_evidenza` (testo o `null`), `documenti_ids`, `fonti_ids`, più i campi di stato e fonte. Stati: quelli del fatto più NON_APPLICABILE.
- `area` (etichette di lavoro, non l'elenco normativo): `gestione_dei_rischi`, `dati_e_governance_dei_dati`, `documentazione_tecnica`, `registrazione_degli_eventi`, `trasparenza_verso_i_deployer`, `sorveglianza_umana`, `accuratezza_robustezza_cibersicurezza`, `sistema_di_gestione_della_qualita`. Nella scheda operativa (esito non BLOCCATO_*) una voce per ciascuna area; un'area non si ripete.
- `evidenza` e stato:

| `evidenza` | Stato | Regole |
| --- | --- | --- |
| `esaminata` | VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI | `examined` true, `source_ref`; `documenti_ids` con almeno un documento `fornito` true; VERIFICATO con `data_fonte` completa |
| `dichiarata` | DICHIARATO o DA_CONFERMARE | `examined` false; nota che cita il messaggio; un documento citato e non fornito può stare in `documenti_ids` |
| `mancante` | MANCANTE | `descrizione_evidenza` null |
| `null` | NON_APPLICABILE | area dichiarata non pertinente dall'utente; nota che cita il messaggio |

- `descrizione_evidenza`: che cosa c'è, con le parole dell'utente o del documento; mai se basta. `null` con MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- `documenti_ids`: id di `documenti` (anche vuoto). `fonti_ids`: almeno un id di `fonti_da_consultare`.

## `documenti[]`
`id`, `categoria` (`valutazione_dei_rischi`, `documentazione_tecnica`, `registro_degli_eventi`, `istruzioni_per_l_uso`, `procedura_interna`, `rapporto_di_prova`, `altro`), `descrizione` (del documento, non il contenuto), `fornito`, più i campi di stato e fonte. Stati: VERIFICATO, DICHIARATO, MANCANTE, DA_CONFERMARE, NON_VERIFICABILE.
- Citato e non fornito: `fornito` false, `examined` false, di solito DICHIARATO, mai VERIFICATO; una domanda può chiederne il testo.
- Fornito: `examined` true; VERIFICATO con data completa, altrimenti DA_CONFERMARE o NON_VERIFICABILE con nota. Solo intestazione, indice o sommario: al massimo DA_CONFERMARE.

## `fonti_da_consultare[]`
Una voce per categoria: `testo_regolamento`, `linee_guida_commissione`, `atti_ue_modificativi_o_attuativi`, `norme_armonizzate_o_specifiche_comuni`. Campi: `id`, `categoria`, `descrizione` (senza numeri di articolo o di allegato), `testo_incollato`, `riferimento_fonte`, più i campi di stato e fonte. Stati: PROPOSTA, VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, NON_APPLICABILE.
- Testo non incollato (anche se scaricato o consultato dall'utente): `testo_incollato` false, `examined` false, PROPOSTA (o NON_APPLICABILE con nota che cita il messaggio), `riferimento_fonte` null.
- Testo incollato: `testo_incollato` true, `examined` true, `source_ref`, `data_fonte`; VERIFICATO con `riferimento_fonte`; due versioni incollate che divergono: CONFLITTO_FONTI con `data_fonte` e `riferimento_fonte` null e le due versioni, ciascuna con la sua data, in `fonti`; `data_fonte`: la data di versione indicata nel testo, altrimenti la data di consultazione dichiarata dall'utente con nota «data di consultazione» (mai la data del messaggio).
- Nella scheda operativa compaiono tutte e quattro le categorie. Anche nella scheda bloccata (BLOCCATO_*) le categorie si elencano, come PROPOSTA se il testo non è incollato; i registri restano vuoti salvo le voci già dichiarate dall'utente o lette in un documento fornito (nessuna voce MANCANTE o proposta dalla skill).

## Domande, rinvii, rifiuti
- `questions[]`: `id`, `text` (un solo punto interrogativo), `resolves`. Al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli essenziali aperti. `resolves`: nome di un fatto o id di una voce aperta (anche un'area con evidenza mancante); id di un documento citato e non fornito; id di una fonte PROPOSTA. Anche: l'id di una voce DICHIARATO senza riscontro testuale, solo se la domanda ne chiede il documento o il testo. Mai un id inesistente né una voce chiusa.
- `rinvii[]`: `skill` (un'altra skill del repo), `motivo` (solo testo). `not_covered[]`: `topic`, `reason`. `refused[]`: `request` (citazione della richiesta), `reason` (può nominare il tema rifiutato, per esempio «giudizio di conformità» o «livello di maturità», anche in `not_covered`; mai un valore come «livello alto»; restano vietati consigli, obblighi, garanzie, importi).

## Esito
BLOCCATO_DA_DATI con un fatto essenziale MANCANTE o DA_CONFERMARE; BLOCCATO_DA_FONTI con uno di essi in CONFLITTO_FONTI o NON_VERIFICABILE; altrimenti PARZIALE se resta un elemento aperto (vedi SKILL), COMPLETO se nessuno. COMPLETO non è un giudizio sui requisiti.

## Cosa la scheda non contiene
Nessun giudizio di conformità o adeguatezza, nessun requisito «soddisfatto», nessuna priorità, lacuna, punteggio o piano di azioni, nessuna categoria o ruolo decisi dalla skill, nessun contenuto dei requisiti scritto a memoria, nessun parere, garanzia, importo, articolo o termine fuori dai campi di fonte, nessun dato personale. Il validatore rifiuta campi come `soddisfatto`, `priorita`, `gap`, `adeguatezza`, `conformita`, `livello_rischio` e, in modo euristico, le formule.

Esempio completo con valori inventati: [`example-high-risk-controls.json`](example-high-risk-controls.json).
