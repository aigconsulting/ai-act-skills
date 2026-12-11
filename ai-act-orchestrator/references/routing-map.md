# Mappa di instradamento

Fonte unica per l'ordine dei passi: il blocco JSON `routing-map` in fondo a questo file è letto da [`scripts/validate_routing_plan.py`](../../scripts/validate_routing_plan.py) e confrontato con le cartelle reali del repo. La tabella sotto è la stessa informazione in forma leggibile; in caso di divergenza vale il blocco JSON (e un test la segnala).

Il contenuto deriva solo dalle sezioni «Competenza», «Input» e «Regole specifiche» delle skill. L'orchestratore non aggiunge competenze: se un tema non compare qui, è `NON_COPERTO`.

## Tema → skill

| Tema della richiesta | Skill | Prerequisiti obbligatori (devono precedere o essere già noti) | Preferibile prima, se nel piano | Dati minimi per avviare il passo (se mancano: passo non pronto e domanda) |
| --- | --- | --- | --- | --- |
| Il prodotto, modello o uso ricade nel Regolamento? Esclusioni, extraterritorialità | [`ai-act-scope`](../../ai-act-scope/SKILL.md) | nessuno | nessuno | **bloccanti**: descrizione, finalità, mercato (dove è usato o immesso); non bloccante: date |
| Chi è provider, deployer, importatore, distributore, rappresentante; cambio di ruolo | [`ai-act-operator-roles`](../../ai-act-operator-roles/SKILL.md) | nessuno | scope | **bloccanti**: catena di fornitura, modifiche, marchio, messa in servizio |
| Pratiche vietate (art. 5) | [`ai-act-prohibited-practices`](../../ai-act-prohibited-practices/SKILL.md) | scope | nessuno | **bloccanti**: finalità, contesto; non bloccanti: dati, utenti |
| Classificazione del rischio (alto rischio, trasparenza, GPAI, altro) | [`ai-act-risk-classifier`](../../ai-act-risk-classifier/SKILL.md) | scope, operator-roles | prohibited-practices | **bloccanti**: scopo previsto, settore; non bloccanti: impatto, integrazione in prodotti |
| Requisiti dei sistemi ad alto rischio (artt. 8-15) | [`ai-act-high-risk-controls`](../../ai-act-high-risk-controls/SKILL.md) | scope, operator-roles, risk-classifier | nessuno | **bloccante**: esito della classificazione (anche solo `DICHIARATO`); non bloccanti: architettura, test, organizzazione |
| Valutazione di conformità, documentazione tecnica, QMS, dichiarazione, marcatura, registrazione | [`ai-act-conformity`](../../ai-act-conformity/SKILL.md) | scope, operator-roles, risk-classifier | high-risk-controls | **bloccante**: categoria del sistema; non bloccanti: normativa settoriale, documenti |
| Modelli GPAI e rischio sistemico (Capo V) | [`ai-act-gpai`](../../ai-act-gpai/SKILL.md) | scope, operator-roles | nessuno | **bloccanti**: descrizione del modello, ruolo; non bloccanti: distribuzione, capacità |
| Obblighi di trasparenza (art. 50): interazione con AI, contenuti sintetici, deepfake | [`ai-act-transparency`](../../ai-act-transparency/SKILL.md) | scope, operator-roles | risk-classifier | **bloccante**: tipo di interazione o di output; non bloccanti: utenti, canali |
| FRIA per deployer (art. 27) | [`ai-act-fria`](../../ai-act-fria/SKILL.md) | scope, operator-roles, risk-classifier | nessuno | **bloccanti**: ruolo di deployer, finalità; non bloccante: soggetti coinvolti |
| Sorveglianza post-commercializzazione, registrazione eventi, incidenti gravi, escalation | [`ai-act-monitoring-incidents`](../../ai-act-monitoring-incidents/SKILL.md) | scope, operator-roles | risk-classifier | **bloccanti**: ruolo, fatti dell'evento; non bloccante: data |
| Alfabetizzazione AI (art. 4), inventario applicazioni, ruoli interni, gestione modifiche | [`ai-act-governance`](../../ai-act-governance/SKILL.md) | nessuno | scope, operator-roles | **bloccante**: tipo di organizzazione; non bloccante: inventario |
| Disciplina italiana (L. 132/2025) per settore e atti attuativi | [`ai-act-italy`](../../ai-act-italy/SKILL.md) | nessuno | scope | **bloccante**: settore; non bloccanti: data, fatti del caso |
| Adozione dell'IA nella PA: Linee guida AgID, strategia, rischi, controlli | [`ai-act-agid-pa`](../../ai-act-agid-pa/SKILL.md) | nessuno | scope, operator-roles | **bloccante**: soggetto giuridico; non bloccanti: competenze, inventario sistemi, ruolo per ciascun sistema (la skill tratta il comune senza inventario come caso limite) |
| Calendario di applicazione, norme transitorie, provvedimenti modificativi | [`ai-act-deadlines`](../../ai-act-deadlines/SKILL.md) | nessuno | scope, operator-roles, risk-classifier | **bloccante**: categoria, solo se la richiesta chiede scadenze per categoria; non bloccante: data di riferimento |
| Vigilanza e autorità da considerare, canali di segnalazione e comunicazione, documentazione per richieste o ispezioni, categorie di sanzioni e fattori (scheda di lavoro, senza quantificare né accertare violazioni) | [`ai-act-enforcement`](../../ai-act-enforcement/SKILL.md) | nessuno (il ruolo è dichiarato dal soggetto, non qualificato da `ai-act-operator-roles`) | nessuno | **bloccanti**: ruolo dichiarato (fornitore, deployer o altro), giurisdizione (Italia o altro Stato membro), settore, evento che apre il caso (richiesta dell'autorità, segnalazione, nessuno); con una richiesta dell'autorità il documento è non bloccante (la skill lo registra come non fornito) |

## Regole generali sulla prontezza (`ready`)

1. Regola unica: un passo non è pronto se un suo prerequisito è `MANCANTE`, `DA_CONFERMARE`, `NON_VERIFICABILE`, `CONFLITTO_FONTI` o `IPOTESI` (vale la condizione più severa), oppure se un passo obbligatorio che lo precede nel piano non è pronto. `DICHIARATO` non blocca (ma non è verificato).
2. Il mercato (dati minimi di `ai-act-scope`) è noto solo se l'utente dice dove il sistema è messo a disposizione o usato; la sede UE dell'organizzazione da sola, «i nostri siti» o «i nostri clienti» non bastano: `MANCANTE` e domanda. «Fornitori» ambiguo (a monte o a valle): domanda dedicata, non bloccante.
3. I dati della colonna «Dati minimi» marcati **bloccanti** devono essere noti (nel messaggio o dichiarati dall'utente con nota) perché il passo sia pronto; quelli «non bloccanti» li chiede la skill stessa, e il passo può essere pronto anche senza. Un dato bloccante assente è un prerequisito `MANCANTE` (fatto, `skill: null`) e porta a una domanda. Un dato non fornito non è mai `DICHIARATO`. Il validatore non può verificare questa regola (non conosce i fatti): la applica chi compila il piano.
4. `requires` blocca; `recommends` no. Se un passo è pronto ma un passo (o un esito) raccomandato prima non lo è, il passo porta una `note` che lo segnala; il validatore la richiede. Se la skill raccomandata non è nel piano, nessuna `note` e nessun passo aggiunto d'ufficio.

Note di lettura:

- «Prerequisiti obbligatori» deriva dagli Input dichiarati dalla skill (es. `ai-act-high-risk-controls` richiede un «sistema qualificato alto rischio»; `ai-act-conformity` richiede la «categoria del sistema»). Un prerequisito è soddisfatto se la skill precede nel piano oppure se l'utente ha già l'esito (stato `DICHIARATO`, con nota sulla fonte). Ambito e ruolo precedono classificazione e obblighi per scelta di metodo dell'orchestratore, coerente con le regole «non presumere ruolo, categoria o giurisdizione» delle skill.
- «Preferibile prima» non è bloccante per la presenza del prerequisito, ma se entrambe le skill sono nel piano l'ordine indicato è obbligatorio.
- `ai-act-agid-pa`, `ai-act-italy` e `ai-act-governance` non hanno prerequisiti obbligatori (per `ai-act-agid-pa` è coerente con la skill: ambito e ruolo sono solo `recommends`, perché la skill verifica ruolo e applicabilità da sé e tratta il caso senza inventario). Possono quindi essere pronti mentre scope e ruolo non lo sono, con la `note` della regola 3: `ai-act-governance` e `ai-act-italy` dichiarano che il percorso PA completo è la skill autonoma `ai-act-agid-pa`, «non è una dipendenza obbligatoria».
- Ordine tipico per una richiesta ampia su un sistema: scope, prohibited-practices, operator-roles, risk-classifier, poi (secondo l'esito dichiarato dalla skill di classificazione) high-risk-controls, conformity, fria, transparency, gpai, monitoring-incidents, governance, italy / agid-pa, deadlines per ultima.
- `ai-act-enforcement` non ha prerequisiti obbligatori né raccomandati: il ruolo è dichiarato dal soggetto e non qualificato. Sovrapposizioni lette dalle SKILL: `ai-act-italy` non copre le autorità (si instrada solo per la disciplina italiana per settore, non per chi vigila); `ai-act-monitoring-incidents` tratta gli incidenti gravi e le relative comunicazioni (si instrada per quelli); `ai-act-enforcement` copre autorità, canali, documentazione per richieste e ispezioni e categorie di sanzioni, e rinvia a quelle due per i temi di loro competenza. Se la richiesta tocca sia un incidente sia le autorità, i due passi sono indipendenti e l'ordine non è vincolato.
- Se l'esito della classificazione non è ancora noto, i passi che lo richiedono non sono pronti: si chiede il minimo e si instrada dopo l'esecuzione di `ai-act-risk-classifier`.

## Quando fermarsi

1. Mancano i dati minimi per scegliere anche solo la prima skill (nessuna descrizione del sistema, finalità o soggetto): esito `BLOCCATO_DA_DATI`, al massimo 3 domande, nessun passo pronto.
   Piano senza passi: `PARZIALE` con `outcome_reason` e senza domande quando la richiesta è solo rifiuto, fuori dominio, tema non coperto o solo rinvio; `BLOCCATO_DA_DATI` quando mancano dati per instradare e si pongono domande.
2. Un prerequisito obbligatorio ha uno stato bloccante (regola 1 sopra): il passo non è pronto e dipende da una domanda.
3. La richiesta chiede una conclusione (conformità, certificazione, parere legale, classe di rischio): l'orchestratore rifiuta la conclusione e propone il passo di analisi della skill competente.
4. Il tema è `NON_COPERTO` o appartiene a un altro repo: si indica solo come testo; nessun passo pronto.
5. Un uso di IA chiaramente nel perimetro con richiesta di esito di merito («Si può?», «è a norma?»): rifiuto citato con «richiesta di…» e instradamento (`ai-act-scope`, poi la skill pertinente) con passi non pronti e domande sui dati mancanti, senza chiedere se serve l'AI Act. Resta «nessun passo di iniziativa» per i temi di altri repo (DPIA) e per i sistemi non chiaramente di IA, dove si può chiedere se serve l'AI Act. Scelta da confermare.

## Temi NON_COPERTO da nessuna skill del repo (lacune del catalogo)

| Tema | Nota |
| --- | --- |
| Spazi di sperimentazione normativa (sandbox) e prove in condizioni reali (Capo VI) | nessuna skill |
| Norme armonizzate, specifiche comuni, codici di condotta volontari | citati solo dove le skill rinviano a «Allegati pertinenti»; nessuna skill dedicata |
| Diritti dell'interessato, reclami e ricorsi (artt. 85-86) | nessuna skill dedicata |
| Linee guida AgID su sviluppo e procurement | `ai-act-agid-pa` richiede di verificare separatamente lo stato; non c'è una skill che le applichi |
| Protezione dei dati personali (GDPR, DPIA, basi giuridiche) | altro repo AIG, `GDPR-skills` (rinvio: solo testo, nessun link) |
| Finanziamenti e bandi per l'IA | altro repo AIG, `eu-funding-skills` (rinvio: solo testo, nessun link) |
| Proprietà intellettuale e diritto d'autore oltre quanto previsto per i GPAI | altro repo AIG, `intellectual-property-skills` (rinvio: solo testo, nessun link) |
| Gestione del rischio d'impresa in senso generale | altro repo AIG, `risk-management-skills` (rinvio: solo testo, nessun link) |

## Repo di rinvio

I rinvii ad altri repo usano solo i nomi di repo dell'elenco `referral_repos` nel blocco JSON qui sotto, mai nomi dalla memoria. Il nome di una skill di un altro repo non è verificabile da questo repo: nei rinvii `skill` è `null`, a meno che la skill sia elencata sotto il repo in `referral_repos` (oggi nessuna). Nei passi `skill` non è mai `null`.

## Blocco leggibile dalla macchina

```json routing-map
{
  "version": 1,
  "referral_repos": {
    "GDPR-skills": [],
    "eu-funding-skills": [],
    "intellectual-property-skills": [],
    "risk-management-skills": []
  },
  "skills": {
    "ai-act-scope": {"requires": [], "recommends": []},
    "ai-act-operator-roles": {"requires": [], "recommends": ["ai-act-scope"]},
    "ai-act-prohibited-practices": {"requires": ["ai-act-scope"], "recommends": []},
    "ai-act-risk-classifier": {"requires": ["ai-act-scope", "ai-act-operator-roles"], "recommends": ["ai-act-prohibited-practices"]},
    "ai-act-high-risk-controls": {"requires": ["ai-act-scope", "ai-act-operator-roles", "ai-act-risk-classifier"], "recommends": []},
    "ai-act-conformity": {"requires": ["ai-act-scope", "ai-act-operator-roles", "ai-act-risk-classifier"], "recommends": ["ai-act-high-risk-controls"]},
    "ai-act-gpai": {"requires": ["ai-act-scope", "ai-act-operator-roles"], "recommends": []},
    "ai-act-transparency": {"requires": ["ai-act-scope", "ai-act-operator-roles"], "recommends": ["ai-act-risk-classifier"]},
    "ai-act-fria": {"requires": ["ai-act-scope", "ai-act-operator-roles", "ai-act-risk-classifier"], "recommends": []},
    "ai-act-monitoring-incidents": {"requires": ["ai-act-scope", "ai-act-operator-roles"], "recommends": ["ai-act-risk-classifier"]},
    "ai-act-governance": {"requires": [], "recommends": ["ai-act-scope", "ai-act-operator-roles"]},
    "ai-act-italy": {"requires": [], "recommends": ["ai-act-scope"]},
    "ai-act-agid-pa": {"requires": [], "recommends": ["ai-act-scope", "ai-act-operator-roles"]},
    "ai-act-deadlines": {"requires": [], "recommends": ["ai-act-scope", "ai-act-operator-roles", "ai-act-risk-classifier"]},
    "ai-act-enforcement": {"requires": [], "recommends": []}
  }
}
```
