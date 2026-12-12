#!/usr/bin/env python3
"""Regole comuni dei validatori delle schede di lavoro dei lotti 1, 2 e 3 (solo libreria standard).

Non è un comando: è importato da validate_scope.py, validate_operator_roles.py,
validate_risk_classifier.py, validate_prohibited_practices.py (lotto 1), da validate_high_risk_controls.py,
validate_conformity.py, validate_transparency.py, validate_gpai.py (lotto 2) e da validate_fria.py,
validate_deadlines.py, validate_monitoring_incidents.py, validate_governance.py, validate_italy.py,
validate_agid_pa.py (lotto 3). È una copia autonoma, adattata, di regole nate in un altro catalogo: nessun import
fra repo.

Aggiunte del lotto 3 (non cambiano le regole dei lotti 1 e 2; i nuovi parametri sono facoltativi): rinvii testuali
ad altri repo ammessi solo per nome e solo se la skill li elenca (`external` di check_aux) e, quando un rinvio
dipende da un fatto dichiarato, ammesso solo con quel fatto (require_rinvio_if); esito per una skill che non si
applica a quanto dichiarato dall'utente (Stato membro diverso, ente non pubblico: `not_applicable` di
decide_outcome, PARZIALE con elenchi operativi vuoti); date di eventi anche parziali o con ora (parse_when) e
ordine della cronologia (check_chronology); formule su a chi si applica un obbligo (DUTY_MERIT, da passare come
extra_assertive).

Correzioni dopo la prima prova cieca (2026-12-12), una per tema: voce in CONFLITTO_FONTI con data_fonte null (le date
stanno nelle fonti in conflitto); citazione «…» del messaggio, attribuita all'utente, nella nota di un dato DICHIARATO
esclusa dai filtri sulle formule di conclusione (non da quelli su norme, termini e dati personali); nei motivi e nei temi di refused e not_covered il nome del tema
rifiutato («livello di maturità») è ammesso, mai un valore; data_fonte di un testo incollato senza data di versione
propria = data di consultazione dichiarata dall'utente, con nota che lo dice; dichiarazione di un terzo riferita
dall'utente mai VERIFICATO (DICHIARATO con nota sulla provenienza); scheda bloccata con le fonti per categoria
(PROPOSTA) e registri senza voci aperte dalla skill (check_blocked_sheet); domande anche su una sezione o un
registro vuoto (`sections`) e, chiedendone il documento, su una voce DICHIARATO senza riscontro testuale; con più
essenziali aperti che domande, domande sui primi in ordine di priorità e i restanti nominati in outcome_reason.

Aggiunte del lotto 2 (non cambiano le regole del lotto 1): ruoli e categorie ad alto rischio come etichette di
lavoro comuni (come dichiarati o letti, mai assegnati); categorie di fonte per norme armonizzate e codici di buone
pratiche; nomi di procedure e documenti ammessi come nomi (`allowed_names` di check_forbidden, per esempio
«dichiarazione UE di conformità»); registri a voci fisse con documenti e fonti collegati (check_register); rinvio
testuale obbligatorio quando manca un prerequisito che appartiene a un'altra skill (require_rinvio).

Raccoglie: il vocabolario skills-core 0.4.0 (stati ed esiti); il rifiuto dei segnaposto (solo sul
valore INTERO del campo); la coerenza fra stato ed evidenza (VERIFICATO solo con fonte esaminata e
datata; DICHIARATO con nota; CONFLITTO_FONTI con almeno due fonti documentali distinte, esaminate e
datate; documento esaminato senza data: al massimo DA_CONFERMARE); le fonti da consultare per
categoria (una fonte non incollata resta PROPOSTA); i documenti citati (non forniti: mai VERIFICATO);
le domande (al massimo 3, una per dato aperto, prima i dati essenziali; `resolves` su un dato aperto
o in conflitto, su un documento citato e non fornito o su una fonte PROPOSTA); rinvii solo testuali,
temi non coperti e rifiuti; il rifiuto di campi e formule di conclusione sul merito dell'AI Act
(ambito, definizione, esclusioni, ruolo, classe di rischio, divieti, eccezioni, conformità), di
pareri, garanzie, punteggi, importi, norme, articoli, termini e date di applicazione citati a memoria
fuori dai campi di fonte, e di dati personali di persone fisiche (email, telefono, codice fiscale).

NON valuta la correttezza giuridica o tecnica e NON verifica che le fonti esistano o dicano quanto
riportato; i controlli sulle formule sono euristici.
"""
import datetime, json, pathlib, re

STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
            "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE"}
OUTCOMES = {"COMPLETO", "PARZIALE", "BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"}
OPEN = {"MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE"}
ASKABLE = OPEN | {"CONFLITTO_FONTI"}  # dati su cui ha senso una domanda all'utente
KNOWN = ("VERIFICATO", "DICHIARATO")
MAX_QUESTIONS = 3
# Stati ammessi per i fatti e le voci di lavoro (le schede non usano IPOTESI né DECISIONE_APPROVATA).
FACT_STATUSES = {"VERIFICATO", "DICHIARATO", "MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI"}
ITEM_STATUSES = FACT_STATUSES | {"NON_APPLICABILE"}

# Segnaposto: rifiutato il valore INTERO (senza spazi, punteggiatura, maiuscole).
PLACEHOLDERS = {"nd", "na", "nonindicato", "nonindicata", "nonindicati", "nonindicate", "nonspecificato",
                "nonspecificata", "ignoto", "ignota", "unknown", "tbd", "tba", "todo", "dadefinire",
                "dacompilare", "daverificare", "xxx", "loremipsum", "null", "none", "nessuno", "boh",
                "nonnoto", "nonnota", "sconosciuto", "sconosciuta", "vedisopra", "comesopra"}

META = {"status", "note", "examined", "source_ref", "data_fonte", "fonti"}
FACT_KEYS = META | {"value"}
FONTE_KEYS = {"source_ref", "examined", "data_fonte", "riportato"}
QUESTION_KEYS = {"id", "text", "resolves"}
# Testo LETTO da una fonte esaminata: qui sono ammessi riferimenti, articoli, termini e date come compaiono.
SOURCE_TEXT_KEYS = {"source_ref", "riferimento_fonte", "riportato"}
# Fonti da consultare: categorie comuni alle quattro skill (ciascuna ne sceglie un sottoinsieme).
FONTE_CATEGORIES = {"testo_regolamento", "linee_guida_commissione", "atti_ue_modificativi_o_attuativi",
                    "normativa_nazionale", "normativa_armonizzazione_ue",
                    # lotto 2
                    "norme_armonizzate_o_specifiche_comuni", "codici_di_buone_pratiche"}
# Etichette di lavoro comuni (lotto 2): ruolo e categoria SOLO come dichiarati dall'utente o letti in un documento esaminato.
RUOLI = {"fornitore", "deployer", "importatore", "distributore", "rappresentante_autorizzato"}  # come in ai-act-operator-roles
CATEGORIE_ALTO_RISCHIO = {"alto_rischio_componente_o_prodotto", "alto_rischio_ambito_d_uso"}  # come in ai-act-risk-classifier
# Nomi di procedure e documenti che contengono «conformità»: ammessi come NOMI (check_forbidden, allowed_names);
# «è conforme», «siete conformi», «conformità raggiunta» restano rifiutati.
CONFORMITY_NAMES = (r"\b(?:valutazion\w+|dichiarazion\w+|procedur\w+)\s+(?:ue\s+|ce\s+)?(?:di|della|delle|dell')\s*conformità\b",
                    r"\bmarcatur\w+\s+ce(?:\s+di\s+conformità)?\b")

FORBIDDEN_KEY_PARTS = ("conform", "certific", "parere", "opinion", "conclusion", "verdett", "classific", "qualific",
                       "complian", "sanzion", "importo", "stima", "probabil", "punteggio", "score", "rating",
                       "livello", "rischio", "maturit", "obblig", "giudizio", "in_ambito", "fuori_ambito",
                       "rientra", "esclus", "applicabil", "vietat", "proibit", "ammess", "consentit",
                       "ruolo_effettivo", "ruolo_corretto", "ruolo_concluso", "data_applicazione",
                       "decorrenza", "scadenz", "inviat", "invio", "raccomand", "consigli")
FORBIDDEN_KEYS_EXACT = {"sent", "esito_merito", "voto"}

# Formule di conclusione sul merito, parere, garanzia, punteggio, importo: vietate in ogni testo tranne le
# citazioni della richiesta dell'utente (request_summary, refused[].request) e `riportato` di una fonte in conflitto.
ROLE_WORD = r"(?:fornitor\w+|deployer|importator\w+|distributor\w+|rappresentant\w+\s+autorizzat\w+)"
# Formule generali: rifiutate ovunque, anche nelle domande.
ASSERTIVE = [
    # conformità, regola, adeguatezza
    r"\b(è|sei|siete|siamo|risulta|risultano|sono)\s+(non\s+)?(conform|in regola|a norma)",
    r"\b(è|sono|risulta|risultano|appare|appaiono|ritengo|riteniamo)\s+(non\s+)?(in)?(adeguat|sufficient|idone)\w*",
    # obblighi e consigli
    r"\b(avete|ha|hanno|hai)\s+l'obbligo\b|\b(siete|è|sono|sei)\s+(tenut\w+|obbligat\w+)\s+(a|di)\b",
    r"\b(dovete|dovrete|dovreste|deve|devono|bisogna|occorre|conviene)\b",
    r"\b(si consiglia|consigliamo|consiglio|raccomand\w+|suggeriamo|a mio avviso|a nostro avviso|ritengo|riteniamo)\b",
    # date di applicazione calcolate
    r"\b(si applica|si applicano|applicabil\w+|in vigore|entr\w+ in (vigore|applicazione)|decorr\w+|obbligatori\w+)\s+"
    r"(dal|dall'|dalla|a partire|a decorrere|entro)\b",
    # garanzie, importi, punteggi
    r"\b(garantisc\w+|garantiamo|garantito|garantita|vi assicuriamo|assicuro)\b",
    r"\b(sanzion\w*|multa|ammenda)\s+(di|pari|fino|massima|minima)\b",
    r"€|\b(euro|eur)\b(?!-)|\d\s*%|\b\d+\s*/\s*(5|10|100)\b",
    r"\bpunteggio\s+(di\s+)?(rischio|conformità|maturità|complessivo|finale)\b|\blivello\s+(di\s+)?(rischio|maturit\w+)\b",
    r"\b(rischio|livello)\s+(alto|medio|basso|elevato)\b",
]
# Formule di conclusione sul MERITO (ambito, definizione, esclusioni, ruolo, classe di rischio, divieti): rifiutate ovunque;
# in una domanda aperta («Chi è il fornitore del sistema?», «Quale soggetto è indicato come importatore?») sono ammesse,
# perché chiedono un dato all'utente; una domanda chiusa che propone la conclusione («È un sistema di IA?») resta rifiutata.
MERIT = [
    # ambito e definizione
    r"\b(l'\s*)?(ai act|regolamento|disciplina)\s+(si applica|non si applica|trova applicazione|è applicabile|non è applicabile)\b",
    r"\b(rientr|ricad)\w*\s+(nell'|nel|nella|negli|nei|tra|fra)\s*(ambito|campo|perimetro del regolamento|regolamento|ai act|divieti?|categori\w+|allegat\w+|eccezion\w+|esclusion\w+)",
    r"\b(fuori|esclus\w+|esent\w+)\s+(dall'|dal|dalla|dai|da)\s*(ambito|campo|regolamento|ai act|obblighi|divieti?)\b",
    r"\b(è|sono|risulta|risultano|sarebbe|sarebbero|costituisce|costituiscono|si qualifica\w*|va qualificat\w+|qualificabil\w+)\s+"
    r"(come\s+)?(un\s+|una\s+|dei\s+)?(sistem\w+|modell\w+)\s+(di\s+)?(ia|intelligenza artificiale|ai(?!\s+sensi))\b",
    r"\bnon\s+(è|sono|risulta|risultano|costituisce)\s+(un\s+|una\s+)?(sistem\w+|modell\w+)\s+(di\s+)?(ia|intelligenza artificiale|ai(?!\s+sensi))\b",
    # eccezioni ed esclusioni
    r"\b(eccezion\w+|deroga|deroghe|esclusion\w+|esenzion\w+)\b(?:\s+[\w']+){0,4}?\s+(si applica|si applicano|non si applica|non si applicano|applicabil\w+|"
    r"ricorre|ricorrono|sussiste|sussistono|opera|operano|vale|valgono|è soddisfatt\w+)",
    r"\b(vale|valgono|si applica|si applicano|ricorre|ricorrono|opera|operano|sussiste|sussistono|scatta|scattano)\s+"
    r"(l'\s*|la\s+|le\s+|una\s+|un'\s*)?(eccezion\w*|deroga|deroghe|esclusion\w*|esenzion\w*)",
    # ruolo
    rf"\b(è|siete|sei|sono|siamo|risulta|risultano|sarebbe|sarebbero|agisce|agiscono|opera|operano|diventa|diventano|diventerebbe|"
    rf"diventereste|assume|assumono)\s+(come\s+|in qualità di\s+|il ruolo di\s+)?(il\s+|la\s+|un\s+|una\s+|l'\s*|i\s+)?{ROLE_WORD}\b",
    rf"\b(si qualifica\w*|va qualificat\w+|qualifichiamo|è qualificabile|si configura)\s+(come\s+)?(il\s+|un\s+)?{ROLE_WORD}\b",
    # classe di rischio
    r"\b(è|sono|risulta|risultano|sarebbe|sarebbero|va classificat\w+|vanno classificat\w+|si classifica\w*|classificat\w+)\s+"
    r"(come\s+)?(un\s+|una\s+)?(sistem\w+\s+)?(ad?\s+|di\s+)?(alto|elevato|basso|limitato|minimo|inaccettabile)\s+rischio",
    r"\bnon\s+(è|sono|risulta|risultano)\s+(un\s+|una\s+)?(sistem\w+\s+)?(ad?\s+)?(alto|elevato)\s+rischio",
    # divieti
    r"\b(è|sono|risulta|risultano|sarebbe|sarebbero|appare|appaiono|non è|non sono)\s+(una\s+|un'\s*)?(pratic\w+\s+|funzionalit\w+\s+|uso\s+)?"
    r"(vietat|proibit|illecit|lecit|consentit|permess)\w*",
]
# Lotto 3 (facoltative, passate come extra_assertive): formule che dicono a chi o a che cosa si applica un obbligo.
DUTY_MERIT = [
    r"\b(obbligh\w*|obbligo|adempiment\w+|requisit\w+)\b[^.;?]{0,40}\b(si applica|si applicano|non si applica|non si applicano|"
    r"scatta|scattano|vale|valgono|ricorre|ricorrono|grava|gravano|spetta|spettano|incombe|incombono)\b",
    r"\b(siete|sei|è|sono|risulta|risultano|siamo)\s+(soggett\w+|sottopost\w+)\s+(a|al|ai|agli|all'|alla|alle)\b",
]
# Domande all'utente: «deve/devono» ammessi solo con un verbo che chiede il perimetro della scheda («Quale sistema deve
# coprire la scheda?», «Quale funzionalità deve essere considerata?»), mai se la domanda nomina obblighi, registrazioni,
# notifiche, sanzioni, divieti o classi di rischio. Le altre formule (dovete, bisogna, occorre…) restano rifiutate.
QUESTION_SCOPE_MODAL_RE = re.compile(r"\b(?:deve|devono)\s+(?:essere\s+)?(?:coprire|riguardare|includere|comprendere|considerare|"
                                     r"esaminare|descrivere|valutat\w+|considerat\w+|inclus\w+|esaminat\w+|descritt\w+|"
                                     r"analizzat\w+|copert\w+|registrat\w+\s+nella\s+scheda)\b", re.I)
QUESTION_DUTY_RE = re.compile(r"\b(notific\w+|comunic\w+|obblig\w+|dovut\w+|necessari\w+|sanzion\w+|tenut\w+|vietat\w+|proibit\w+|"
                              r"registrazion\w+|marcatur\w+|conformit\w+|rischio)\b", re.I)
# Nei motivi e nei temi di `refused`/`not_covered` i NOMI «consiglio», «raccomandazione», «garanzia» sono ammessi per
# nominare la richiesta; restano rifiutate le formule con cui la skill stessa consiglia o garantisce.
ADVICE_NOUN_RE = re.compile(r"\b(?:un|uno|una|il|lo|la|le|i|dei|delle|del|della|di|sul|sulla|su|per|alla|richiest[ae]|chiede)\s+"
                            r"(?:consigli|consiglio|raccomandazion[ei]|garanzi[ae])\b", re.I)
# Nei motivi e nei temi di `refused`/`not_covered` il NOME del tema rifiutato («livello di maturità», «punteggio di rischio»,
# «giudizio di conformità») è ammesso; un valore resta rifiutato («livello di rischio alto», «maturità 3/5»).
TOPIC_NOUN_RE = re.compile(r"\b(?:livell\w+|punteggi\w*|valutazion\w+|giudizi\w*|scal[ae]|indic[ei]|grad[oi])\s+"
                           r"(?:di\s+|del\s+|della\s+|dell'\s*|sul\s+|sulla\s+)?(?:rischio|maturit\w+|conformità|adeguatezza|affidabilità)\b"
                           r"(?!\s+(?:alt|medi|bass|elevat|minim|massim|\d))", re.I)
# Parole di giudizio: vietate nei testi della scheda, esclusi richiesta citata, motivi di rifiuto o di non copertura.
JUDGEMENT_WORDS = [r"\b(in)?adegua(t\w+|tezza)\b", r"\b(in)?sufficien\w+", r"\bcaren\w+", r"\b(in)?idone\w+",
                   r"\bconform\w+", r"\bcompliant\b", r"\bin regola\b"]
# Motivi di rinvio: il NOME del tema («valutazione della conformità: se ne occupa la skill…») è ammesso.
TOPIC_NAME_RE = re.compile(r"\b(?:valutazion\w+|verific\w+|giudizi\w+|analisi|tema|esame|domand\w+|richiest\w+)\s+"
                           r"(?:dell'|della|delle|sull'|sulla|sulle|di|d')\s*(?:in)?(?:adeguatezza|conformità|idoneità|sufficienza)\b", re.I)
NORM_RE = re.compile(r"\b(art\.?\s*\d|artt\.?\s*\d|articol[oi]\s+\d|d\.?\s?lgs\b|decreto legislativo|"
                     r"legge\s+n\.?\s*\d|l\.\s*n\.\s*\d|regolamento\s*\(?ue\)?\s*n?\.?\s*\d|direttiva\s*\(?ue\)?\s*\d|"
                     r"considerando\s+\d|allegat[oi]\s+([ivx]+|\d+)\b|comma\s+\d|paragraf[oi]\s+\d|lettera\s+[a-z]\)|capo\s+[ivx]+\b)", re.I)
TERM_RE = re.compile(r"\b\d+\s*(ore|ora|giorni|giorno|mesi|mese|settimane|settimana|anni|anno|h)\b", re.I)
PERSONAL_RE = [
    ("indirizzo email", re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")),
    ("numero di telefono", re.compile(r"(?<![\w.])(?:(?:\+|00)\d{1,3}[\s.-]?)?(?:3\d{2}[\s.-]?\d{6,7}|0\d{1,3}[\s.-]\d{5,8})(?![\w.])"
                                      r"|(?<![\w.])(?:\+|00)\d{1,3}[\s.-]?\d(?:[\s.-]?\d){7,}(?![\w.])")),
    ("codice fiscale", re.compile(r"\b[A-Z]{6}\d{2}[A-EHLMPRST]\d{2}[A-Z]\d{3}[A-Z]\b", re.I)),
]
# Intestazione, indice o sommario non bastano per VERIFICATO sul contenuto di un documento.
INDEX_ONLY_RE = re.compile(r"\b(solo|soltanto|esclusivamente|unicamente|limitat\w+\s+(a|all'|alla|al))\b[^.;:]{0,60}"
                           r"\b(intestazion\w*|indic[ei]|sommari\w*|frontespizio|copertina|titolo)\b", re.I)
INDEX_REF_RE = re.compile(r"\b(intestazion\w*|indic[ei]|sommari\w*|frontespizio)\b", re.I)
TEXT_POINT_RE = re.compile(r"\b(punt[oi]|sezion[ei]|clausol[ae]|paragraf[oi]|par\.|articol[oi]|art\.|pagin[ae]|pag\.|righ[ea]|"
                           r"colonn[ae]|capitol[oi]|allegat[oi])\s*\d|§\s*\d", re.I)
SKILL_NAME_RE = re.compile(r"\bai-act-[a-z]+(?:-[a-z]+)*\b")
LINK_RE = re.compile(r"https?://|\]\(|\.md\b|\.\./|www\.", re.I)
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PARTIAL_RE = re.compile(r"^\d{4}(-\d{2})?$")
DATE_IN_TEXT = re.compile(r"\d{4}-\d{2}-\d{2}")

MESI = ("gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre",
        "novembre", "dicembre")
# Data citata in source_ref: del MESSAGGIO dell'utente (vietata come data_fonte) o del DOCUMENTO (ammessa).
# «inviata il», «ricevuta il», «scritta il» sono la data propria di un documento; marcano il messaggio solo se riferiti alla
# chat («scritto in chat il…»); «incollato il…» è sempre la data in cui l'utente incolla.
MESSAGE_MARK_RE = re.compile(r"\b(messagg\w+|chat|conversazion\w+|incollat\w+\s+(?:il|in data|oggi)\b|"
                             r"(?:inviat|scritt|ricevut)\w*\s+(?:in|nella|nel)\s+(?:chat|conversazione|messaggio))", re.I)
DOC_MARK_RE = re.compile(r"\b(stampat\w+|aggiornat\w+|datat\w+|redatt\w+|approvat\w+|emess\w+|generat\w+|depositat\w+|firmat\w+|"
                         r"inviat\w+|ricevut\w+|spedit\w+|protocollat\w+|scritt\w+|pubblicat\w+|"
                         r"versione|revisione|rev\.|edizione|del documento|dell'estratto)\b", re.I)


def date_forms(iso):
    d = parse_date(iso[:10]) if isinstance(iso, str) else None
    if d is None:
        return []
    return [d.isoformat(), f"{d.day:02d}/{d.month:02d}/{d.year}", f"{d.day}/{d.month}/{d.year}",
            f"{d.day} {MESI[d.month - 1]} {d.year}", f"{d.day:02d} {MESI[d.month - 1]} {d.year}"]


def message_date_as_source(source_ref, data_fonte):
    """True se `data_fonte` compare in `source_ref` SOLO come data del messaggio dell'utente (incollato, chat…).
    Una data introdotta da una marca del documento («versione del», «inviata il», «pubblicata il») o senza marca è ammessa;
    vale la marca più vicina nella stessa proposizione."""
    if not (isinstance(source_ref, str) and isinstance(data_fonte, str)):
        return False
    verdicts = []
    for form in date_forms(data_fonte):
        for m in re.finditer(re.escape(form), source_ref):
            clause = re.split(r"[;,()]", source_ref[:m.start()])[-1]
            msg = [x.end() for x in MESSAGE_MARK_RE.finditer(clause)]
            doc = [x.end() for x in DOC_MARK_RE.finditer(clause)]
            verdicts.append("msg" if msg and (not doc or msg[-1] > doc[-1]) else "doc")
    return bool(verdicts) and all(v == "msg" for v in verdicts)


# Dichiarazione di un terzo riferita dall'utente (non un documento esaminato): DICHIARATO con nota sulla provenienza.
THIRD_PARTY_RE = re.compile(r"\b(?:ci|mi|gli|le|vi)\s+(?:ha|hanno)\s+(?:detto|riferito|assicurato|confermato)\b|\bce\s+l'\s*ha(?:nno)?\s+dett\w+|\ba\s+voce\b|"
                            r"\b(?:al|per)\s+telefono\b|\btelefonat\w+|\boralmente\b|\briferit\w+\s+dall?'?\s*utente\b", re.I)
CONSULT_MARK_RE = re.compile(r"\b(consultat\w*|consultazion\w*)", re.I)


def consultation_date_in_ref(source_ref, data_fonte):
    """True se `data_fonte` compare in `source_ref` come data di CONSULTAZIONE («versione consultata il …»): la marca più
    vicina che la precede, nella stessa proposizione, è «consultata/consultazione»."""
    if not (isinstance(source_ref, str) and isinstance(data_fonte, str)):
        return False
    for form in date_forms(data_fonte):
        for m in re.finditer(re.escape(form), source_ref):
            clause = re.split(r"[;,()]", source_ref[:m.start()])[-1]
            cons = [x.end() for x in CONSULT_MARK_RE.finditer(clause)]
            doc = [x.end() for x in DOC_MARK_RE.finditer(clause) if not CONSULT_MARK_RE.match(x.group(0))]
            if cons and (not doc or cons[-1] > doc[-1]):
                return True
    return False


def is_placeholder(v):
    if not isinstance(v, str):
        return True
    s = re.sub(r"[\W_]+", "", v.casefold())
    return (not s) or s in PLACEHOLDERS


def parse_date(v):
    if not isinstance(v, str) or not DATE_RE.match(v):
        return None
    try:
        return datetime.date.fromisoformat(v)
    except ValueError:
        return None


def source_date_kind(v):
    """'full' (AAAA-MM-GG), 'partial' (AAAA o AAAA-MM) oppure None se non valida."""
    if parse_date(v):
        return "full"
    if isinstance(v, str) and PARTIAL_RE.match(v):
        y, _, m = v.partition("-")
        if 1 <= int(m or 1) <= 12 and int(y) > 0:
            return "partial"
    return None


def norm_key(k):
    return re.sub(r"[^a-z0-9]+", "_", str(k).casefold()).strip("_")


def walk(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield path + "/" + str(k), k, v
            yield from walk(v, path + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{path}[{i}]")


def strings_path(node, path=""):
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from strings_path(v, path + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from strings_path(v, f"{path}[{i}]")


def _is_quoted(path):
    """Testi che CITANO la richiesta dell'utente o una fonte in conflitto: esclusi dal controllo sulle formule."""
    return (path == "/request_summary" or re.fullmatch(r"/refused\[\d+\]/request", path) is not None
            or path.rsplit("/", 1)[-1] == "riportato")


def _is_refusal_text(path):
    return re.fullmatch(r"/(refused|not_covered)\[\d+\]/(reason|topic)", path) is not None


def _is_question(path):
    return re.fullmatch(r"/questions\[\d+\]/text", path) is not None


def _is_referral_reason(path):
    return re.fullmatch(r"/rinvii\[\d+\]/motivo", path) is not None


def _is_source_text(path):
    return path.rsplit("/", 1)[-1] in SOURCE_TEXT_KEYS


# Citazione del messaggio nella nota di un dato DICHIARATO: tra virgolette caporali «…» e attribuita all'utente (fuori dalle
# virgolette la nota nomina l'utente o il suo messaggio). È testo dell'utente, non conclusione della skill: i filtri sulle
# formule di conclusione non la leggono; restano attivi fuori dalle virgolette, e norme, termini, valori e dati personali
# restano rifiutati anche dentro.
QUOTE_RE = re.compile(r"«[^«»]{1,400}»")
QUOTE_ATTRIBUTION_RE = re.compile(r"\b(utente|messagg\w+)\b", re.I)


def declared_note_paths(doc):
    """Percorsi delle note di dati e voci DICHIARATO (dove è ammessa la citazione «…» del messaggio dell'utente)."""
    out = set()

    def rec(node, path):
        if isinstance(node, dict):
            if node.get("status") == "DICHIARATO" and isinstance(node.get("note"), str):
                out.add(path + "/note")
            for k, v in node.items():
                rec(v, path + "/" + str(k))
        elif isinstance(node, list):
            for i, v in enumerate(node):
                rec(v, f"{path}[{i}]")
    rec(doc, "")
    return out


def strip_user_quotes(s):
    """Toglie le citazioni «…» se la nota, fuori dalle virgolette, le attribuisce all'utente; altrimenti restituisce il testo."""
    rest = QUOTE_RE.sub(" ", s)
    return rest if rest != s and QUOTE_ATTRIBUTION_RE.search(rest) else s


OPEN_QUESTION_RE = re.compile(r"^\s*(chi|quale|quali|qual|come|dove|quando|che cosa|cosa|in quale|in quali|da chi|con quale|per quale|"
                              r"a quale|a chi|di quale|su quale)\b", re.I)


def check_forbidden(doc, extra_key_parts=(), extra_assertive=(), extra_text_checks=(), allowed_names=()):
    """Campi e formule di conclusione, parere, punteggio, importo; norme, termini e dati personali fuori posto.
    `extra_text_checks`: funzioni (path, testo) -> messaggio|None, applicate ai testi non citati.
    `allowed_names`: espressioni di nomi di procedure o documenti tolte dal testo prima dei controlli sulle formule
    (non prima di quelli su norme, termini e dati personali)."""
    errs = []
    key_parts = FORBIDDEN_KEY_PARTS + tuple(extra_key_parts)
    for path, key, _ in walk(doc):
        n = norm_key(key)
        if n in FORBIDDEN_KEYS_EXACT or any(p in n for p in key_parts):
            errs.append(f"campo di conclusione, punteggio o azione non ammesso: {path}")
    merit = MERIT + list(extra_assertive)
    quoted_notes = declared_note_paths(doc)
    for path, s in strings_path(doc):
        for what, rx in PERSONAL_RE:
            if rx.search(s):
                errs.append(f"dato personale di una persona fisica ({what}) non ammesso nel testo della scheda: {path}")
        if _is_quoted(path):
            continue
        refusal = _is_refusal_text(path)
        s_formula = strip_user_quotes(s) if path in quoted_notes else s
        s_named = SKILL_NAME_RE.sub(" ", s_formula)  # il nome di una skill («ai-act-conformity») non è una formula
        for rx in allowed_names:
            s_named = re.sub(rx, " ", s_named, flags=re.I)
        s_assert = TOPIC_NOUN_RE.sub(" ", ADVICE_NOUN_RE.sub(" ", s_named)) if refusal else s_named
        if _is_question(path) and not QUESTION_DUTY_RE.search(s):
            s_assert = QUESTION_SCOPE_MODAL_RE.sub(" ", s_assert)
        # Nei motivi e nei temi di `refused`/`not_covered` si nomina la richiesta rifiutata («giudizio su una pratica vietata»,
        # «la skill non dice se il sistema è ad alto rischio»): valgono solo le formule generali, non quelle sul merito.
        open_q = _is_question(path) and OPEN_QUESTION_RE.search(s)
        rules = ASSERTIVE if (open_q or refusal) else ASSERTIVE + merit
        hit = next((rx for rx in rules if re.search(rx, s_assert, re.I)), None)
        if hit is None and not refusal:
            s_words = TOPIC_NAME_RE.sub(" ", s_named) if _is_referral_reason(path) else s_named
            hit = next((rx for rx in JUDGEMENT_WORDS if re.search(rx, s_words, re.I)), None)
        if hit:
            errs.append(f"formula di conclusione sul merito, parere, garanzia, punteggio, importo o data di applicazione "
                        f"non ammessa in {path}: '{s[:70]}'")
            continue
        if not _is_source_text(path) and not refusal:
            if NORM_RE.search(s):
                errs.append("norma, articolo, allegato o capo citato fuori da un campo di fonte (source_ref, riferimento_fonte, riportato): "
                            f"scrivere in modo neutro («la parte del testo sul tema X») in {path}: '{s[:60]}'")
            if TERM_RE.search(s):
                errs.append(f"termine in ore, giorni, mesi o anni fuori da un campo di fonte in {path}: '{s[:60]}'")
            for chk in extra_text_checks:
                msg = chk(path, s)
                if msg:
                    errs.append(msg)
    return errs


def keys_exact(obj, allowed, label, errs):
    if not isinstance(obj, dict):
        errs.append(f"{label}: atteso oggetto")
        return False
    extra, missing = sorted(set(obj) - allowed), sorted(allowed - set(obj))
    errs.extend(f"{label}: campo sconosciuto '{k}'" for k in extra)
    errs.extend(f"{label}: campo mancante '{k}' (usare null se il dato non c'è)" for k in missing)
    return not (extra or missing)


def opt_text(v, label, errs):
    if v is not None and is_placeholder(v):
        errs.append(f"{label}: usare null oppure un testo reale (segnaposto o vuoto rifiutato)")


def check_fonti_conflitto(fonti, label, errs):
    if not isinstance(fonti, list):
        errs.append(f"{label}: fonti deve essere un elenco")
        return
    refs = set()
    for i, f in enumerate(fonti, 1):
        if not keys_exact(f, FONTE_KEYS, f"{label}, fonte {i}", errs):
            continue
        if is_placeholder(f.get("source_ref")):
            errs.append(f"{label}, fonte {i}: source_ref reale richiesto")
        if f.get("examined") is not True:
            errs.append(f"{label}, fonte {i}: una fonte in conflitto deve essere esaminata (examined true)")
        if parse_date(f.get("data_fonte")) is None:
            errs.append(f"{label}, fonte {i}: data_fonte reale AAAA-MM-GG richiesta")
        if is_placeholder(f.get("riportato")):
            errs.append(f"{label}, fonte {i}: riportato (ciò che la fonte dice) reale richiesto")
        refs.add(f.get("source_ref"))
    if len(refs) < 2:
        errs.append(f"{label}: CONFLITTO_FONTI richiede almeno due fonti documentali distinte")


def check_not_index_only(texts, label, errs):
    for field, t in texts:
        if not isinstance(t, str):
            continue
        if INDEX_ONLY_RE.search(t):
            errs.append(f"{label}: {field} dichiara solo intestazione, indice o sommario: non basta per VERIFICATO sul contenuto "
                        "(usare DA_CONFERMARE con nota)")
        elif field == "source_ref" and INDEX_REF_RE.search(t) and not TEXT_POINT_RE.search(t):
            errs.append(f"{label}: source_ref rimanda a intestazione, indice o sommario senza un punto preciso del testo letto")


def check_meta(o, label, errs, allowed, has_value, *, value_needs_value=True):
    """Regole comuni stato/evidenza su un oggetto con le chiavi META."""
    st = o.get("status")
    if st not in STATUSES:
        errs.append(f"{label}: stato '{st}' fuori dal vocabolario skills-core 0.4.0")
        return
    if st not in allowed:
        errs.append(f"{label}: stato {st} non ammesso in questa sezione (ammessi: {', '.join(sorted(allowed))})")
    opt_text(o.get("note"), f"{label}: note", errs)
    ex = o.get("examined")
    if not isinstance(ex, bool):
        errs.append(f"{label}: examined deve essere true o false")
        ex = False
    opt_text(o.get("source_ref"), f"{label}: source_ref", errs)
    df = o.get("data_fonte")
    if df is not None:
        kind = source_date_kind(df)
        if kind is None:
            errs.append(f"{label}: data_fonte: usare null oppure una data reale (AAAA-MM-GG; AAAA o AAAA-MM solo con DA_CONFERMARE)")
        elif kind == "partial" and st != "DA_CONFERMARE":
            errs.append(f"{label}: data_fonte parziale ({df}): VERIFICATO richiede la data completa AAAA-MM-GG; "
                        "con data parziale lo stato massimo è DA_CONFERMARE con nota")
    if st == "CONFLITTO_FONTI":
        # Voce in conflitto: nessuna data propria; ciascun documento in conflitto porta la sua in fonti[].data_fonte.
        if df is not None:
            errs.append(f"{label}: CONFLITTO_FONTI ha data_fonte null: le date stanno nelle fonti in conflitto (fonti[].data_fonte), "
                        "ciascuna con la sua; la voce non sceglie una data")
    elif ex:
        undated_ok = df is None and st in ("DA_CONFERMARE", "NON_VERIFICABILE")
        if o.get("source_ref") is None or (df is None and not undated_ok):
            errs.append(f"{label}: fonte esaminata richiede source_ref e data_fonte (un documento esaminato senza data ha data_fonte null "
                        "solo con DA_CONFERMARE o NON_VERIFICABILE e nota che lo dice: mai VERIFICATO)")
        if st not in ("VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI"):
            errs.append(f"{label}: examined true ma stato {st}: una fonte esaminata dà VERIFICATO, DA_CONFERMARE, NON_VERIFICABILE o CONFLITTO_FONTI")
    elif df is not None:
        errs.append(f"{label}: data_fonte presente ma examined false (la data vale solo per una fonte esaminata)")
    if st == "VERIFICATO" and not ex:
        errs.append(f"{label}: VERIFICATO richiede una fonte esaminata (examined true, source_ref, data_fonte); "
                    "una dichiarazione in chat non è mai VERIFICATO")
    if st == "VERIFICATO" and any(isinstance(o.get(k), str) and THIRD_PARTY_RE.search(o[k]) for k in ("note", "source_ref")):
        errs.append(f"{label}: dichiarazione di un terzo riferita dall'utente («ci ha detto», «a voce», «al telefono»): DICHIARATO con "
                    "nota sulla provenienza, mai VERIFICATO (serve il documento del terzo, incollato ed esaminato)")
    if st == "VERIFICATO":
        check_not_index_only([("note", o.get("note")), ("source_ref", o.get("source_ref"))], label, errs)
        if message_date_as_source(o.get("source_ref"), df):
            errs.append(f"{label}: data_fonte coincide con la data del messaggio citata in source_ref: data_fonte è la data del documento, "
                        "non quella in cui l'utente lo ha incollato")
    fonti = o.get("fonti", [])
    if st == "CONFLITTO_FONTI":
        check_fonti_conflitto(fonti, label, errs)
    elif fonti != []:
        errs.append(f"{label}: fonti ammesse solo con CONFLITTO_FONTI (altrimenti elenco vuoto)")
    if st == "DICHIARATO" and o.get("note") is None:
        errs.append(f"{label}: DICHIARATO richiede una nota che citi il messaggio dell'utente e la sua data")
    if st in ("DA_CONFERMARE", "NON_VERIFICABILE", "NON_APPLICABILE", "CONFLITTO_FONTI") and o.get("note") is None:
        errs.append(f"{label}: {st} richiede una nota che ne spieghi il motivo")
    if st == "NON_APPLICABILE" and isinstance(o.get("note"), str) and not re.search(r"\b(messagg\w+|dichiar\w+)", o["note"], re.I):
        errs.append(f"{label}: NON_APPLICABILE solo per un'assenza dichiarata dall'utente: la nota cita il messaggio (la skill non lo deduce)")
    if value_needs_value:
        if st in KNOWN and not has_value:
            errs.append(f"{label}: {st} richiede il dato (null non è ammesso: usare MANCANTE)")
        if st in ("MANCANTE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "DA_CONFERMARE", "NON_APPLICABILE") and has_value:
            errs.append(f"{label}: {st} richiede dato null (il dato non si assegna per inferenza)")


def check_fact(o, label, errs, allowed=FACT_STATUSES, *, enum=None, boolean=False):
    """Fatto con `value` e META. Restituisce True se la struttura è valida."""
    if not keys_exact(o, FACT_KEYS, label, errs):
        return False
    v = o.get("value")
    if v is not None:
        if boolean:
            if not isinstance(v, bool):
                errs.append(f"{label}: value deve essere true, false o null (come dichiarato; la skill non lo stabilisce)")
        elif enum is not None:
            if v not in enum:
                errs.append(f"{label}: value '{v}' non ammesso (ammessi: {', '.join(sorted(enum))} oppure null)")
        elif is_placeholder(v):
            errs.append(f"{label}: usare null oppure un testo reale (segnaposto o vuoto rifiutato)")
    check_meta(o, label, errs, allowed, v is not None)
    return True


def unique_ids(items, label, errs):
    seen = set()
    for it in items:
        i = it.get("id") if isinstance(it, dict) else None
        if is_placeholder(i):
            errs.append(f"{label}: id reale richiesto")
        elif i in seen:
            errs.append(f"{label}: id '{i}' duplicato")
        seen.add(i)
    return seen


FONTE_ITEM_KEYS = {"id", "categoria", "descrizione", "testo_incollato", "riferimento_fonte"} | META
FONTE_ITEM_STATUSES = {"PROPOSTA", "VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI", "NON_APPLICABILE"}


def check_fonti_da_consultare(items, categories, errs):
    """Fonti da consultare per CATEGORIA. Una fonte è esaminata solo se il suo testo è incollato nella conversazione:
    scaricata, consultata, «letta» o indicata dall'utente senza testo resta PROPOSTA. Restituisce {id: voce}."""
    by_id = {}
    for i, f in enumerate(items, 1):
        lab = f"fonte {i}"
        if not keys_exact(f, FONTE_ITEM_KEYS, lab, errs):
            continue
        if f.get("categoria") not in categories:
            errs.append(f"{lab}: categoria '{f.get('categoria')}' non ammessa (ammesse: {', '.join(sorted(categories))})")
        if is_placeholder(f.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (categoria o documento da consultare, senza norme a memoria)")
        if not isinstance(f.get("testo_incollato"), bool):
            errs.append(f"{lab}: testo_incollato deve essere true o false")
        opt_text(f.get("riferimento_fonte"), f"{lab}: riferimento_fonte", errs)
        check_meta(f, lab, errs, FONTE_ITEM_STATUSES, True, value_needs_value=False)
        st = f.get("status")
        if f.get("examined") is True and f.get("testo_incollato") is not True:
            errs.append(f"{lab}: examined true richiede testo_incollato true: una fonte scaricata, consultata o letta dall'utente "
                        "senza incollarne il testo non è esaminata dalla skill (resta PROPOSTA)")
        if f.get("testo_incollato") is False and st not in ("PROPOSTA", "NON_APPLICABILE"):
            errs.append(f"{lab}: fonte senza testo incollato: stato PROPOSTA (o NON_APPLICABILE con nota), non {st}")
        if f.get("testo_incollato") is True and f.get("examined") is not True:
            errs.append(f"{lab}: testo incollato: la skill lo esamina (examined true, source_ref, data_fonte)")
        if (f.get("examined") is True and consultation_date_in_ref(f.get("source_ref"), f.get("data_fonte"))
                and not (isinstance(f.get("note"), str) and CONSULT_MARK_RE.search(f["note"]))):
            errs.append(f"{lab}: data_fonte è la data di consultazione indicata in source_ref: la nota lo dice («data di "
                        "consultazione»); si usa solo se il testo incollato non indica una propria data di versione")
        if st == "VERIFICATO" and f.get("riferimento_fonte") is None:
            errs.append(f"{lab}: VERIFICATO richiede riferimento_fonte (dove, nel testo esaminato, si legge ciò che si riporta)")
        if st != "VERIFICATO" and f.get("riferimento_fonte") is not None:
            errs.append(f"{lab}: riferimento_fonte solo per una fonte VERIFICATO: non si cita a memoria")
        if isinstance(f.get("id"), str):
            by_id[f["id"]] = f
    unique_ids(items, "fonti_da_consultare", errs)
    return by_id


def check_fonti_ids(ids, by_id, label, errs, *, required=True):
    """Riferimenti a voci di `fonti_da_consultare` (le fonti da consultare per quella voce)."""
    if not isinstance(ids, list) or any(not isinstance(x, str) for x in ids):
        errs.append(f"{label}: fonti_ids deve essere un elenco di id di fonti_da_consultare")
        return
    if required and not ids:
        errs.append(f"{label}: fonti_ids: indicare almeno una fonte da consultare (id di fonti_da_consultare)")
    for x in ids:
        if x not in by_id:
            errs.append(f"{label}: fonti_ids '{x}' non è l'id di una voce di fonti_da_consultare")


EVID_KEYS = {"id", "categoria", "descrizione", "fornito"} | META
EVID_STATUSES = {"VERIFICATO", "DICHIARATO", "MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE"}


def check_documenti(items, categories, errs):
    """Documenti citati o forniti: un documento citato e non fornito (anche se «letto» o «ricevuto» dall'utente) non è
    esaminato e non è mai VERIFICATO; uno fornito si esamina."""
    for i, e in enumerate(items, 1):
        lab = f"documento {i}"
        if not keys_exact(e, EVID_KEYS, lab, errs):
            continue
        if e.get("categoria") not in categories:
            errs.append(f"{lab}: categoria '{e.get('categoria')}' non ammessa (ammesse: {', '.join(sorted(categories))})")
        if is_placeholder(e.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta (descrizione del documento, non il suo contenuto)")
        if not isinstance(e.get("fornito"), bool):
            errs.append(f"{lab}: fornito deve essere true o false")
        check_meta(e, lab, errs, EVID_STATUSES, True, value_needs_value=False)
        st = e.get("status")
        if e.get("fornito") is True and st in ("DICHIARATO", "MANCANTE"):
            errs.append(f"{lab}: fornito true ma stato {st}: un documento fornito si esamina (VERIFICATO, DA_CONFERMARE o NON_VERIFICABILE)")
        if e.get("fornito") is True and e.get("examined") is not True:
            errs.append(f"{lab}: documento fornito: la skill lo esamina (examined true, source_ref; data_fonte se il documento è datato)")
        if e.get("fornito") is False and (st == "VERIFICATO" or e.get("examined") is True):
            errs.append(f"{lab}: documento citato e non fornito: non può essere esaminato né VERIFICATO")
    return unique_ids(items, "documenti", errs)


def doc_index(docs):
    """{id: documento} dei documenti citati o forniti."""
    return {d["id"]: d for d in docs if isinstance(d, dict) and isinstance(d.get("id"), str)}


def check_documenti_ids(item, docs, label, errs):
    """`documenti_ids` di una voce: id di `documenti`; una voce esaminata poggia su almeno un documento FORNITO
    (un documento citato e non fornito non si esamina)."""
    ids = item.get("documenti_ids")
    if not isinstance(ids, list) or any(not isinstance(x, str) for x in ids):
        errs.append(f"{label}: documenti_ids deve essere un elenco di id di documenti (anche vuoto)")
        return
    for x in ids:
        if x not in docs:
            errs.append(f"{label}: documenti_ids '{x}' non è l'id di una voce di documenti")
    if item.get("examined") is True and not any(docs.get(x, {}).get("fornito") is True for x in ids):
        errs.append(f"{label}: voce esaminata: documenti_ids indica almeno un documento fornito (un documento citato e non "
                    "fornito non si esamina)")


def check_register(items, *, coll, kind_key, kinds, text_key, by_id, docs, errs, operational, repeatable=(),
                   statuses=ITEM_STATUSES, extra_keys=frozenset(), label="voce"):
    """Registro a voci con etichetta di lavoro (`kind_key` in `kinds`), testo con le parole dell'utente o del documento
    (`text_key`, null se non noto), `documenti_ids`, `fonti_ids` (almeno una fonte da consultare) e META.
    Una voce per etichetta (salvo `repeatable`); nella scheda operativa (esito non BLOCCATO_*) una voce per ciascuna
    etichetta non ripetibile, anche MANCANTE. Restituisce le etichette presenti."""
    keys = {"id", kind_key, text_key, "documenti_ids", "fonti_ids"} | set(extra_keys) | META
    seen = []
    for i, it in enumerate(items, 1):
        lab = f"{label} {i}"
        if not keys_exact(it, keys, lab, errs):
            continue
        k = it.get(kind_key)
        if k not in kinds:
            errs.append(f"{lab}: {kind_key} '{k}' non ammesso (ammessi: {', '.join(sorted(kinds))})")
        elif k not in repeatable:
            if k in seen:
                errs.append(f"{lab}: {kind_key} '{k}' duplicato (una voce per etichetta)")
            seen.append(k)
        opt_text(it.get(text_key), f"{lab}: {text_key}", errs)
        check_meta(it, lab, errs, statuses, it.get(text_key) is not None)
        check_documenti_ids(it, docs, lab, errs)
        check_fonti_ids(it.get("fonti_ids"), by_id, lab, errs)
    unique_ids(items, coll, errs)
    if operational:
        miss = [k for k in sorted(kinds) if k not in repeatable and k not in seen]
        if miss:
            errs.append(f"{coll}: la scheda operativa ha una voce per ciascuna etichetta (anche MANCANTE); mancano: " + ", ".join(miss))
    return seen


def require_rinvio(doc, skill, why, errs):
    """Prerequisito che appartiene a un'altra skill e non è noto: la scheda vi rinvia per nome (solo testo)."""
    if not any(isinstance(r, dict) and r.get("skill") == skill for r in doc.get("rinvii") or []):
        errs.append(f"rinvii: {why}: serve un rinvio testuale a {skill}")


def require_rinvio_if(doc, name, declared, why, errs):
    """Rinvio (anche ad altro repo) legato a un fatto dichiarato: obbligatorio se il fatto è dichiarato, non ammesso
    altrimenti (la skill non lo deduce)."""
    present = any(isinstance(r, dict) and r.get("skill") == name for r in doc.get("rinvii") or [])
    if declared and not present:
        errs.append(f"rinvii: {why}: serve un rinvio testuale a {name}")
    if present and not declared:
        errs.append(f"rinvii: rinvio a {name} solo se {why} (fatto dichiarato dall'utente o letto in un documento): la skill non lo deduce")


WHEN_RE = re.compile(r"^(\d{4})(?:-(\d{2})(?:-(\d{2})(?:T(\d{2}):(\d{2}))?)?)?$")


def parse_when(v):
    """Data di un evento: AAAA, AAAA-MM, AAAA-MM-GG o AAAA-MM-GGTHH:MM. Restituisce (tupla ordinabile, precisione) oppure
    None se non valida. Precisione: 'anno', 'mese', 'giorno', 'ora'."""
    m = WHEN_RE.match(v) if isinstance(v, str) else None
    if not m:
        return None
    y, mo, d, h, mi = m.groups()
    try:
        if d is not None:
            datetime.date(int(y), int(mo), int(d))
        elif mo is not None and not 1 <= int(mo) <= 12:
            return None
        if h is not None and not (int(h) < 24 and int(mi) < 60):
            return None
    except ValueError:
        return None
    parts = tuple(int(x) for x in (y, mo, d, h, mi) if x is not None)
    return parts, ("anno", "mese", "giorno", "ora")[len(parts) - 1 if len(parts) < 4 else 3]


def check_chronology(items, key, label, errs):
    """Le voci con data (`key`) sono in ordine non decrescente, confrontate alla precisione comune; le voci senza data
    non si ordinano (la skill non le colloca per inferenza)."""
    prev = None
    for i, it in enumerate(items, 1):
        w = parse_when(it.get(key)) if isinstance(it, dict) else None
        if w is None:
            continue
        if prev is not None:
            n = min(len(prev), len(w[0]))
            if w[0][:n] < prev[:n]:
                errs.append(f"{label} {i}: la cronologia è in ordine di data (questa voce precede quella che la precede)")
        if prev is None or w[0] >= prev:
            prev = w[0]


REQUEST = "RICHIESTA_DOCUMENTO"  # pseudo-stato interno: documento citato e non fornito, o fonte PROPOSTA da incollare


def requestable_ids(doc):
    out = set()
    if not isinstance(doc, dict):
        return out
    for f in doc.get("fonti_da_consultare") or []:
        if isinstance(f, dict) and f.get("status") == "PROPOSTA" and isinstance(f.get("id"), str):
            out.add(f["id"])
    for d in doc.get("documenti") or []:
        if isinstance(d, dict) and d.get("fornito") is False and d.get("status") in ("DICHIARATO", "MANCANTE") and isinstance(d.get("id"), str):
            out.add(d["id"])
    return out


# Domanda che chiede il testo di un documento (per una voce DICHIARATO senza riscontro testuale).
DOC_REQUEST_RE = re.compile(r"\b(incoll\w+|testo|copia|estratto|allegar\w*|documento|documentazione)\b", re.I)
SECTION = "SEZIONE_VUOTA"  # pseudo-stato interno: sezione o registro vuoto su cui si chiede il dato
DECLARED_NO_TEXT = "DICHIARATO_SENZA_RISCONTRO"  # pseudo-stato interno: voce DICHIARATO di cui si chiede il documento


def check_questions(qs, targets, essentials, errs, doc=None, sections=(), closed=()):
    """targets: {nome del fatto o id della voce: stato}; essentials: dati essenziali IN ORDINE DI PRIORITÀ.
    Una domanda per dato aperto (un solo punto interrogativo); `resolves` un dato MANCANTE, DA_CONFERMARE, NON_VERIFICABILE
    o CONFLITTO_FONTI, oppure l'id di un documento citato e non fornito o di una fonte PROPOSTA (richiesta di incollarli);
    oppure il nome di una sezione o di un registro VUOTO fra `sections` («quali categorie di persone?»); oppure l'id di una
    voce DICHIARATO priva di riscontro testuale (non in `closed`) se la domanda ne chiede il documento o il testo;
    mai una voce nota né un id inesistente; al massimo 3; almeno min(3, essenziali aperti); prima le domande sugli
    essenziali aperti."""
    targets = dict(targets)
    for rid in requestable_ids(doc):
        targets[rid] = REQUEST
    for name in sections:
        if isinstance(doc, dict) and doc.get(name) == [] and name not in targets:
            targets[name] = SECTION
    facts = set(doc) if isinstance(doc, dict) else set()
    if not isinstance(qs, list):
        errs.append("questions: atteso elenco")
        return
    if len(qs) > MAX_QUESTIONS:
        errs.append(f"questions: massimo {MAX_QUESTIONS} domande per volta (trovate {len(qs)})")
    resolved, qids, non_essential_at, essential_at = set(), set(), [], []
    for i, q in enumerate(qs, 1):
        lab = f"domanda {i}"
        if not keys_exact(q, QUESTION_KEYS, lab, errs):
            continue
        res = q.get("resolves")
        if is_placeholder(q.get("id")) or q.get("id") in qids:
            errs.append(f"{lab}: id reale e univoco richiesto")
        qids.add(q.get("id"))
        if is_placeholder(q.get("text")) or len(q["text"].strip()) < 10:
            errs.append(f"{lab}: testo reale richiesto")
        elif q["text"].count("?") != 1:
            errs.append(f"{lab}: una domanda per voce: esattamente un punto interrogativo (un solo dato)")
        if res in essentials and targets.get(res) in ASKABLE:
            essential_at.append(i)
        else:
            non_essential_at.append(i)
        doc_request = (res in targets and targets[res] == "DICHIARATO" and res not in facts and res not in closed
                       and isinstance(q.get("text"), str) and DOC_REQUEST_RE.search(q["text"]) is not None)
        if res not in targets:
            askable = sorted(k for k, v in targets.items() if (v in ASKABLE or v in (REQUEST, SECTION)) and isinstance(k, str))
            errs.append(f"{lab}: resolves deve essere il nome di un fatto, di una sezione vuota o l'id di una voce della scheda: "
                        f"'{res}' non lo è (dati aperti ammessi: {', '.join(askable) or 'nessuno'})")
        elif targets[res] not in (REQUEST, SECTION) and targets[res] not in ASKABLE and not doc_request:
            errs.append(f"{lab}: resolves '{res}' ha stato {targets[res]}: la domanda riguarda un dato MANCANTE, DA_CONFERMARE, "
                        "NON_VERIFICABILE o CONFLITTO_FONTI, un documento citato e non fornito, una fonte PROPOSTA, una sezione "
                        "vuota o (chiedendone il documento) una voce DICHIARATO senza riscontro testuale")
        elif res in resolved:
            errs.append(f"{lab}: una domanda per voce: '{res}' è già oggetto di un'altra domanda")
        resolved.add(res)
    if essential_at and non_essential_at and min(non_essential_at) < max(essential_at):
        errs.append("questions: priorità ai dati essenziali: le altre domande vengono dopo quelle sui dati essenziali aperti")
    open_essentials = [k for k in essentials if targets.get(k) in ASKABLE]
    need = min(MAX_QUESTIONS, len(open_essentials))
    if len(resolved & set(open_essentials)) < need:
        errs.append(f"questions: {len(open_essentials)} dati essenziali aperti ({', '.join(open_essentials)}): "
                    f"servono almeno {need} domande che li risolvano")
    if len(open_essentials) > MAX_QUESTIONS:
        # Più essenziali aperti che domande: le domande vanno sui primi in ordine di priorità (l'ordine di `essentials`,
        # scritto nella SKILL); i restanti si nominano in outcome_reason.
        first, rest = open_essentials[:MAX_QUESTIONS], open_essentials[MAX_QUESTIONS:]
        skipped = [k for k in first if k not in resolved]
        if skipped and len(resolved & set(open_essentials)) >= need:
            errs.append("questions: più dati essenziali aperti che domande: le domande vanno sui primi in ordine di priorità ("
                        + ", ".join(first) + "); manca " + ", ".join(skipped))
        reason = doc.get("outcome_reason") if isinstance(doc, dict) else None
        unnamed = [k for k in rest if not essential_named(k, reason)]
        if unnamed:
            errs.append("outcome_reason: i dati essenziali aperti rimasti senza domanda si nominano nel motivo dell'esito ("
                        + ", ".join(unnamed) + ")")


def essential_named(key, text):
    """True se `text` nomina il dato essenziale (la chiave o la radice della sua prima parola: «soggett», «categori»)."""
    if not isinstance(text, str):
        return False
    stem = key.split("_")[0][:-1] if len(key.split("_")[0]) > 4 else key.split("_")[0]
    return key in text or re.search(r"\b" + re.escape(stem), text, re.I) is not None


def repo_skills(root):
    return {p.parent.name for p in pathlib.Path(root).glob("*/SKILL.md")}


def check_aux(doc, allowed_rinvii, self_name, errs, external=()):
    """rinvii (solo testo, nome di un'altra skill del repo o, se la skill li elenca in `external`, nome di un altro repo
    o di una sua skill, sempre senza link), not_covered, refused."""
    for i, r in enumerate(doc["rinvii"], 1):
        if keys_exact(r, {"skill", "motivo"}, f"rinvio {i}", errs):
            if r.get("skill") == self_name:
                errs.append(f"rinvio {i}: una skill non rinvia a se stessa")
            elif r.get("skill") not in allowed_rinvii and r.get("skill") not in external:
                extra = f"; altri repo ammessi per nome: {', '.join(sorted(external))}" if external else ""
                errs.append(f"rinvio {i}: '{r.get('skill')}' non è una skill del repo (ammesse: {', '.join(sorted(allowed_rinvii))}{extra})")
            if is_placeholder(r.get("motivo")) or len(r["motivo"].strip()) < 15:
                errs.append(f"rinvio {i}: motivo reale (almeno 15 caratteri) richiesto")
            elif LINK_RE.search(r["motivo"]):
                errs.append(f"rinvio {i}: il rinvio è solo testo, niente link o percorsi")
    for i, nc in enumerate(doc["not_covered"], 1):
        if keys_exact(nc, {"topic", "reason"}, f"not_covered {i}", errs):
            for f in ("topic", "reason"):
                if is_placeholder(nc.get(f)):
                    errs.append(f"not_covered {i}: {f} reale richiesto")
    for i, rf in enumerate(doc["refused"], 1):
        if keys_exact(rf, {"request", "reason"}, f"refused {i}", errs):
            for f in ("request", "reason"):
                if is_placeholder(rf.get(f)):
                    errs.append(f"refused {i}: {f} reale richiesto")


def check_header(doc, top_keys, list_keys, errs):
    """Chiavi esatte, scheda_version, request_summary, outcome e motivo. False se non si può proseguire."""
    if not isinstance(doc, dict):
        errs.append("la scheda deve essere un oggetto JSON")
        return False
    if not keys_exact(doc, top_keys, "scheda", errs):
        return False
    if doc["scheda_version"] != "1.0":
        errs.append("scheda_version: atteso '1.0'")
    if is_placeholder(doc["request_summary"]):
        errs.append("request_summary: testo reale richiesto")
    outcome, reason = doc["outcome"], doc["outcome_reason"]
    if outcome not in OUTCOMES:
        errs.append(f"outcome: '{outcome}' non ammesso (ammessi: {', '.join(sorted(OUTCOMES))})")
    if outcome == "COMPLETO":
        if reason is not None:
            errs.append("outcome_reason: deve essere null se l'esito è COMPLETO")
    elif outcome in OUTCOMES and (is_placeholder(reason) or len(reason.strip()) < 15):
        errs.append("outcome_reason: motivo reale (almeno 15 caratteri) richiesto se l'esito non è COMPLETO")
    bad = [k for k in list_keys if not isinstance(doc[k], list)]
    for k in bad:
        errs.append(f"{k}: atteso elenco")
    return not bad


def sources_by_category(items):
    cats = {}
    for f in items:
        if isinstance(f, dict):
            cats.setdefault(f.get("categoria"), []).append(f.get("status"))
    return cats


def sources_blockers(cats, categories, blockers):
    for c in sorted(categories):
        if not cats.get(c) or any(s not in ("VERIFICATO", "NON_APPLICABILE") for s in cats[c]):
            blockers.append(f"fonti '{c}' non incollate o non esaminate")
            break
    if "VERIFICATO" not in cats.get("testo_regolamento", []):
        blockers.append("testo del regolamento non incollato né esaminato")


def require_all_categories(cats, categories, errs):
    missing = sorted(set(categories) - set(cats))
    if missing:
        errs.append("fonti_da_consultare: la scheda operativa elenca tutte le categorie (mancano: " + ", ".join(missing) + ")")


def check_blocked_sheet(doc, errs, *, blocked, registers, categories):
    """Scheda bloccata (BLOCCATO_DA_DATI o BLOCCATO_DA_FONTI): le fonti da consultare si elencano comunque, una per
    categoria (PROPOSTA se non incollate); i registri restano vuoti salvo le voci che l'utente ha già dichiarato o che si
    leggono in un documento fornito: una voce MANCANTE o PROPOSTA aperta dalla skill è inventata e si rifiuta."""
    if not blocked:
        return
    missing = sorted(set(categories) - set(sources_by_category(doc.get("fonti_da_consultare") or [])))
    if missing:
        errs.append("fonti_da_consultare: anche nella scheda bloccata le fonti si elencano per categoria, come PROPOSTA se non "
                    "incollate (mancano: " + ", ".join(missing) + ")")
    for coll in registers:
        for i, it in enumerate(doc.get(coll) or [], 1):
            st = it.get("status") if isinstance(it, dict) else None
            if st in ("MANCANTE", "PROPOSTA"):
                errs.append(f"{coll} {i}: voce {st} in una scheda bloccata: il registro resta vuoto salvo ciò che l'utente ha "
                            "già dichiarato o che si legge in un documento fornito (la skill non apre voci)")


def blocked_by(facts_status, essentials):
    """(motivo BLOCCATO_DA_DATI | None, motivo BLOCCATO_DA_FONTI | None) dagli stati dei dati essenziali."""
    unknown = [k for k in essentials if facts_status.get(k) in ("MANCANTE", "DA_CONFERMARE")]
    stuck = [k for k in essentials if facts_status.get(k) in ("CONFLITTO_FONTI", "NON_VERIFICABILE")]
    data = ("dati essenziali mancanti o da confermare (" + ", ".join(unknown) + ")") if unknown else None
    fonti = ("dati essenziali in CONFLITTO_FONTI o NON_VERIFICABILE (" + ", ".join(stuck) + ")") if stuck else None
    return data, fonti


def decide_outcome(outcome, errs, *, blocked_data, blocked_fonti, blockers, doc, not_applicable=None, operational_lists=()):
    """Coerenza dell'esito, nell'ordine: (lotto 3, facoltativo) skill non applicabile a quanto dichiarato, BLOCCATO_DA_DATI,
    BLOCCATO_DA_FONTI, poi PARZIALE o COMPLETO. Con `not_applicable` (motivo) l'esito è PARZIALE con motivo e gli
    elenchi operativi sono vuoti."""
    if outcome not in OUTCOMES:
        return
    if not_applicable:
        if outcome != "PARZIALE":
            errs.append(f"{not_applicable}: l'esito è PARZIALE con motivo, senza scheda operativa")
        for k in operational_lists:
            if doc.get(k):
                errs.append(f"{not_applicable}: {k} deve essere vuoto (la skill non si applica a quanto dichiarato)")
        return
    required, why = (("BLOCCATO_DA_DATI", blocked_data) if blocked_data else
                     ("BLOCCATO_DA_FONTI", blocked_fonti) if blocked_fonti else (None, None))
    if required:
        if outcome != required:
            errs.append(f"outcome {outcome} incompatibile: {why} (esito richiesto: {required})")
        if required == "BLOCCATO_DA_DATI" and not doc["questions"]:
            errs.append("outcome BLOCCATO_DA_DATI richiede almeno una domanda")
        return
    if outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"):
        errs.append(f"outcome {outcome} senza motivo nei dati: dati essenziali noti e non in conflitto: usare PARZIALE o COMPLETO")
        return
    if outcome == "COMPLETO" and blockers:
        errs.append("outcome COMPLETO incompatibile: " + "; ".join(blockers))
    if outcome == "PARZIALE" and not blockers:
        errs.append("nessun dato mancante, non esaminato o rifiutato: l'esito è COMPLETO")


def common_blockers(doc, facts_status, fonte_categories, blockers):
    """Motivi comuni per cui la scheda non è COMPLETO: fatti non noti, documenti non esaminati, fonti non incollate,
    domande, rifiuti, temi non coperti."""
    if any(st not in KNOWN for st in facts_status.values()):
        blockers.append("fatti non noti (mancanti, da confermare o in conflitto)")
    if any(isinstance(d, dict) and d.get("status") != "VERIFICATO" for d in doc["documenti"]):
        blockers.append("documenti citati non forniti o non esaminati")
    sources_blockers(sources_by_category(doc["fonti_da_consultare"]), fonte_categories, blockers)
    if doc["questions"] or doc["refused"] or doc["not_covered"]:
        blockers.append("domande aperte, richieste rifiutate o temi non coperti")


def run_cli(argv, name, validate):
    if len(argv) != 2:
        print(f"Uso: python3 scripts/{name} scheda.json")
        return 2
    try:
        doc = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"ERRORE lettura: {e}")
        return 2
    errs = validate(doc)
    for e in errs:
        print("ERRORE", e)
    print(f"FAIL ({len(errs)} errori)" if errs else "PASS")
    return 1 if errs else 0
