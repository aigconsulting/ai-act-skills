# Mappa di instradamento

Fonte unica per l'ordine dei passi: il blocco JSON `routing-map` in fondo a questo file è letto da [`scripts/validate_routing_plan.py`](../../scripts/validate_routing_plan.py) e confrontato con le cartelle reali del repo. La tabella sotto è la stessa informazione in forma leggibile; in caso di divergenza vale il blocco JSON (e un test la segnala).

Il contenuto deriva solo dalle sezioni «Competenza», «Input» e «Regole specifiche» delle skill. L'orchestratore non aggiunge competenze: se un tema non compare qui, è `NON_COPERTO`.

## Tema → skill

| Tema della richiesta | Skill | Prerequisiti obbligatori (devono precedere o essere già noti) | Preferibile prima, se nel piano | Fermarsi e chiedere se manca |
| --- | --- | --- | --- | --- |
| Il prodotto, modello o uso ricade nel Regolamento? Esclusioni, extraterritorialità | [`ai-act-scope`](../../ai-act-scope/SKILL.md) | nessuno | nessuno | descrizione tecnica, finalità, mercato e date |
| Chi è provider, deployer, importatore, distributore, rappresentante; cambio di ruolo | [`ai-act-operator-roles`](../../ai-act-operator-roles/SKILL.md) | nessuno | scope | catena di fornitura, modifiche, marchio, messa in servizio |
| Pratiche vietate (art. 5) | [`ai-act-prohibited-practices`](../../ai-act-prohibited-practices/SKILL.md) | scope | nessuno | finalità, dati, contesto, utenti |
| Classificazione del rischio (alto rischio, trasparenza, GPAI, altro) | [`ai-act-risk-classifier`](../../ai-act-risk-classifier/SKILL.md) | scope, operator-roles | prohibited-practices | scopo previsto, settore, impatto, integrazione in prodotti |
| Requisiti dei sistemi ad alto rischio (artt. 8-15) | [`ai-act-high-risk-controls`](../../ai-act-high-risk-controls/SKILL.md) | scope, operator-roles, risk-classifier | nessuno | esito della classificazione, architettura, test, organizzazione |
| Valutazione di conformità, documentazione tecnica, QMS, dichiarazione, marcatura, registrazione | [`ai-act-conformity`](../../ai-act-conformity/SKILL.md) | scope, operator-roles, risk-classifier | high-risk-controls | categoria del sistema, normativa settoriale, documenti disponibili |
| Modelli GPAI e rischio sistemico (Capo V) | [`ai-act-gpai`](../../ai-act-gpai/SKILL.md) | scope, operator-roles | nessuno | descrizione del modello, distribuzione, capacità, ruolo |
| Obblighi di trasparenza (art. 50): interazione con AI, contenuti sintetici, deepfake | [`ai-act-transparency`](../../ai-act-transparency/SKILL.md) | scope, operator-roles | risk-classifier | interfacce, output, utenti, canali |
| FRIA per deployer (art. 27) | [`ai-act-fria`](../../ai-act-fria/SKILL.md) | scope, operator-roles, risk-classifier | nessuno | ruolo di deployer, finalità, soggetti coinvolti |
| Sorveglianza post-commercializzazione, registrazione eventi, incidenti gravi, escalation | [`ai-act-monitoring-incidents`](../../ai-act-monitoring-incidents/SKILL.md) | scope, operator-roles | risk-classifier | ruolo, fatti dell'evento, data |
| Alfabetizzazione AI (art. 4), inventario applicazioni, ruoli interni, gestione modifiche | [`ai-act-governance`](../../ai-act-governance/SKILL.md) | nessuno | scope, operator-roles | tipo di organizzazione, inventario disponibile |
| Disciplina italiana (L. 132/2025) per settore e atti attuativi | [`ai-act-italy`](../../ai-act-italy/SKILL.md) | nessuno | scope | settore, data, fatti del caso |
| Adozione dell'IA nella PA: Linee guida AgID, strategia, rischi, controlli | [`ai-act-agid-pa`](../../ai-act-agid-pa/SKILL.md) | nessuno | scope, operator-roles | soggetto giuridico e competenze, inventario sistemi, ruolo per ciascun sistema |
| Calendario di applicazione, norme transitorie, provvedimenti modificativi | [`ai-act-deadlines`](../../ai-act-deadlines/SKILL.md) | nessuno | scope, operator-roles, risk-classifier | data di riferimento e categoria (se la scadenza dipende dalla categoria) |

Note di lettura:

- «Prerequisiti obbligatori» deriva dagli Input dichiarati dalla skill (es. `ai-act-high-risk-controls` richiede un «sistema qualificato alto rischio»; `ai-act-conformity` richiede la «categoria del sistema»). Un prerequisito è soddisfatto se la skill precede nel piano oppure se l'utente ha già l'esito (stato `DICHIARATO`, con nota sulla fonte). Ambito e ruolo precedono classificazione e obblighi per scelta di metodo dell'orchestratore, coerente con le regole «non presumere ruolo, categoria o giurisdizione» delle skill.
- «Preferibile prima» non è bloccante per la presenza del prerequisito, ma se entrambe le skill sono nel piano l'ordine indicato è obbligatorio.
- `ai-act-agid-pa`, `ai-act-italy` e `ai-act-governance` non hanno prerequisiti obbligatori: `ai-act-governance` e `ai-act-italy` dichiarano che il percorso PA completo è la skill autonoma `ai-act-agid-pa`, «non è una dipendenza obbligatoria».
- Ordine tipico per una richiesta ampia su un sistema: scope, prohibited-practices, operator-roles, risk-classifier, poi (secondo l'esito dichiarato dalla skill di classificazione) high-risk-controls, conformity, fria, transparency, gpai, monitoring-incidents, governance, italy / agid-pa, deadlines per ultima.
- Se l'esito della classificazione non è ancora noto, i passi che lo richiedono non sono pronti: si chiede il minimo e si instrada dopo l'esecuzione di `ai-act-risk-classifier`.

## Quando fermarsi

1. Mancano i dati minimi per scegliere anche solo la prima skill (nessuna descrizione del sistema, finalità o soggetto): esito `BLOCCATO_DA_DATI`, al massimo 3 domande, nessun passo pronto.
2. Un prerequisito obbligatorio è `MANCANTE` o `DA_CONFERMARE`: il passo non è pronto e dipende da una domanda.
3. La richiesta chiede una conclusione (conformità, certificazione, parere legale, classe di rischio): l'orchestratore rifiuta la conclusione e propone il passo di analisi della skill competente.
4. Il tema è `NON_COPERTO` o appartiene a un altro repo: si indica solo come testo; nessun passo pronto.

## Temi NON_COPERTO da nessuna skill del repo (lacune del catalogo)

| Tema | Nota |
| --- | --- |
| Sanzioni, poteri delle autorità di vigilanza e procedure di controllo (Capi XII-XIII dell'AI Act) | nessuna skill; le competenze sono solo di mappatura degli obblighi |
| Spazi di sperimentazione normativa (sandbox) e prove in condizioni reali (Capo VI) | nessuna skill |
| Norme armonizzate, specifiche comuni, codici di condotta volontari | citati solo dove le skill rinviano a «Allegati pertinenti»; nessuna skill dedicata |
| Diritti dell'interessato, reclami e ricorsi (artt. 85-86) | nessuna skill dedicata |
| Linee guida AgID su sviluppo e procurement | `ai-act-agid-pa` richiede di verificare separatamente lo stato; non c'è una skill che le applichi |
| Protezione dei dati personali (GDPR, DPIA, basi giuridiche) | altro repo AIG, `GDPR-skills` (solo testo, nessun link) |
| Finanziamenti e bandi per l'IA | altro repo AIG, `eu-funding-skills` (solo testo, nessun link) |
| Proprietà intellettuale e diritto d'autore oltre quanto previsto per i GPAI | altro repo AIG, `intellectual-property-skills` (solo testo, nessun link) |
| Gestione del rischio d'impresa in senso generale | altro repo AIG, `risk-management-skills` (solo testo, nessun link) |

## Blocco leggibile dalla macchina

```json routing-map
{
  "version": 1,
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
    "ai-act-deadlines": {"requires": [], "recommends": ["ai-act-scope", "ai-act-operator-roles", "ai-act-risk-classifier"]}
  }
}
```
