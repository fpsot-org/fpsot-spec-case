# Terms needed

Entries in the format of `termbase/terms.yaml` of fpsot-spec-writing, for a pull request to the term base.
The pages of this specification write these terms in plain text for now, and will use the term attributes once the term base has them.
French forms marked "to confirm" have no record that the writer could check in the Grand dictionnaire terminologique (GDT) of the Office québécois de la langue française or in TERMIUM Plus.
French forms that come from a French text that the research read say so in their source.
The term base already holds *case*, *clock*, *legal hold*, *reference number*, *status projection*, *request for information*, *decision record*, *deploying body*, *conformance class*, *visibility class*, *retention class*, *tombstone* and *acting party*, which these pages reuse.

## Decisions for the lead (provisional French forms)

1. **case → « affaire »**, approved on 2026-11-26. The term base defines it as what a body works on after an application. A case may also open on the body's own motion, on a referral, on a complaint or on an appeal, so the entry below widens the definition. The French form stays.
2. **owner of a case → « titulaire de l'affaire »**. « Responsable » collides with « organisme responsable » (deploying body) and with the role *handler*; *titulaire* names the one accountable person or queue. To confirm.
3. **stalled → « en souffrance »**, after the usage « dossier en souffrance » for a file that waits with no action. *Bloquée* is the plainer candidate. To confirm.
4. **exhibit → « pièce »**, the usage of Québec tribunals for a document filed in a matter. To confirm.
5. **notice of intent → « préavis »**. Article 5 of the Loi sur la justice administrative asks the authority to inform the person beforehand of its intention; *avis d'intention* is the literal candidate. To confirm.
6. **hold**: the pages say "hold" in English and « préservation » in French, for the *legal hold* (« préservation de la preuve ») that the term base already holds. No new entry; the lead may prefer the full form in each French sentence.
7. **handler → « agent de traitement »**, the role of the staff member who handles the substance, in the concept scheme `case-participant-roles`. To confirm.
8. **rendition → « version dérivée »**, as the French text of APP-064 already says for an attachment. A redacted rendition is a « copie caviardée ».
9. **Spelling of our codes.** English prose is US spelling, so the example case type and folder say `pleasure-craft-license-cancellation` and `license-cancellation`, where the plan said "licence". The term base holds `pleasure-craft-license`, in the same spelling.
10. **Class names.** The model names its extension rule `ExtensionNoticeRule` and its status projection `CaseStatusProjection`, since the imported applications model already holds `ExtensionRule` and `StatusProjection`.
11. **Concept schemes.** The eight schemes in `vocabularies/` take URIs under `https://fpsot.org/vocabularies/`. No other FPSOT specification publishes a scheme there yet, so the lead may prefer another base before the first release.
12. **Security categories.** The `ca-federal` profile maps Protected A, B and C after a federal standard that the research did not read; the labels « Protégé A, B, C » follow federal usage and are to be verified with the standard.
13. **full-grant outcome → « issue d'acceptation totale »**: the outcome of a decision type that grants in full what the party asked, which makes a decision link not adverse (CAS-066, after APP-032). *Acceptation intégrale* is the other candidate. To confirm.
14. **review case → « affaire de révision »**: the new case that a review, a reconsideration, an appeal or a revision opens, and that a batch review opens for a decided case (CAS-101, CAS-106). The pages already say « affaire de révision » for a revision; the lead may prefer a wider form, such as « affaire de recours », for appeals. To confirm.
15. **request for information in a case → « tâche de demande de renseignements »**: in a case that no application opened, the task that carries a request for information (CAS-083). To confirm.
16. **Concept scheme dates.** The Turtle sources of the eight schemes carry `dct:modified` 2026-12-08 and `dct:publisher` <https://fpsot.org/>, which VOC-035 and VOC-053 ask for; the release should set the date of the tag. Five schemes are open lists (a minor release can add concepts) and three are closed (closure reasons, link kinds, expiry effects), since the rules name each of their codes (VOC-037).
17. **Role labels.** The French labels of `case-participant-roles` mix epicene forms (« Personne demanderesse ») and masculine generics (« Représentant », « Décideur », « Agent de traitement », « Intervenant »). The lead may pick one approach under the OQLF guidance on epicene writing; this pass leaves the labels as they are.

```yaml
  - id: case
    kind: term
    en: {full: "case", definition: "A matter that a public body handles until it closes, whether an application, the body's own motion, a referral, a complaint or an appeal opened it."}
    fr: {full: "affaire", definition: "Question qu’un organisme public traite jusqu’à sa fermeture, qu’une demande, l’initiative de l’organisme, un renvoi, une plainte ou un recours l’ait ouverte."}
    source: {name: "FPSOT case specification, CAS-030; wider definition that replaces the one from APP-032; French form approved by the lead on 2026-11-26", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: case-type
    kind: term
    en: {full: "case type", definition: "A kind of case that one body handles, published as versioned data with its regime, its clocks, its roles and its decision types."}
    fr: {full: "type d’affaire", definition: "Genre d’affaire qu’un organisme traite, publié en données versionnées avec son régime, ses décomptes, ses rôles et ses types de décision."}
    source: {name: "FPSOT case specification, CAS-020; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: case-owner
    kind: term
    en: {full: "owner", definition: "The one person, or the one queue of a named unit, that answers for an open case at a given time."}
    fr: {full: "titulaire de l’affaire", definition: "Personne unique, ou file unique d’une unité nommée, qui répond d’une affaire ouverte à un moment donné."}
    source: {name: "FPSOT case specification, CAS-037; French form to confirm, see decision 2", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: stalled-case
    kind: term
    en: {full: "stalled case", definition: "An open case that nothing moves, such as one with no open task and no running clock, or one whose tasks or requests all wait past their time, which the service flags."}
    fr: {full: "affaire en souffrance", definition: "Affaire ouverte que rien ne fait avancer, comme une affaire sans tâche ouverte ni décompte en cours, ou dont les tâches ou les demandes attendent toutes au-delà de leur délai, que le service signale."}
    source: {name: "FPSOT case specification, CAS-038; French form to confirm, see decision 3", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: procedural-regime
    kind: term
    en: {full: "procedural regime", definition: "The set of steps that the law asks of a kind of case, such as an administrative regime with a duty of fairness or an adjudicative regime with impartial hearings."}
    fr: {full: "régime procédural", definition: "Ensemble des étapes que la loi exige pour un genre d’affaire, comme un régime administratif d’équité ou un régime juridictionnel avec audiences impartiales."}
    source: {name: "FPSOT case specification, CAS-022, after the two chapters of the Loi sur la justice administrative; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: milestone
    kind: term
    en: {full: "milestone", definition: "A dated fact of a case, apart from its state, such as a complete file or a hearing held."}
    fr: {full: "jalon", definition: "Fait daté d’une affaire, distinct de son état, comme un dossier complet ou une audience tenue."}
    source: {name: "FPSOT case specification, CAS-039, after the milestone of CMMN 1.1; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: suspension
    kind: term
    en: {full: "suspension", definition: "A stop of a clock for a while, with its reason, its cause and the notice sent, which pauses or restarts the clock as its case type says."}
    fr: {full: "suspension", definition: "Arrêt temporaire d’un décompte, avec son motif, sa cause et l’avis envoyé, qui met le décompte en pause ou le fait repartir selon son type d’affaire."}
    source: {name: "FPSOT case specification, CAS-062 and CAS-064; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: extension
    kind: term
    en: {full: "extension", definition: "A later date for a clock, with its legal source, who decided it and the notice when the law asks for one."}
    fr: {full: "prolongation", definition: "Date plus tardive pour un décompte, avec sa source juridique, la personne qui l’a décidée et l’avis quand la loi en exige un."}
    source: {name: "FPSOT case specification, CAS-063; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: expiry-effect
    kind: term
    en: {full: "expiry effect", definition: "What the law of a profile says follows when a clock expires, such as none, a deemed acceptance or a recourse, which a case service only states."}
    fr: {full: "effet de l’expiration", definition: "Ce que la loi d’un profil prévoit à l’expiration d’un décompte, comme aucun effet, une acceptation implicite ou un recours, et qu’un service ne fait qu’indiquer."}
    source: {name: "FPSOT case specification, CAS-065; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: deemed-acceptance
    kind: term
    en: {full: "deemed acceptance", definition: "An acceptance that the law draws from the silence of a body once a time limit passes."}
    fr: {full: "acceptation implicite", definition: "Acceptation que la loi tire du silence d’un organisme une fois un délai écoulé."}
    source: {name: "Code des relations entre le public et l'administration, article L231-1, read in a reproduction, to be verified", url: "https://www.legifrance.gouv.fr/codes/texte_lc/LEGITEXT000031366350/", checked: "2026-12-07"}
  - id: deemed-rejection
    kind: term
    en: {full: "deemed rejection", definition: "A rejection that the law draws from the silence of a body once a time limit passes."}
    fr: {full: "rejet implicite", definition: "Rejet que la loi tire du silence d’un organisme une fois un délai écoulé."}
    source: {name: "Code des relations entre le public et l'administration, article L231-4, read in a reproduction, to be verified; Loi sur l'accès, article 52 (refus réputé)", url: "https://www.legisquebec.gouv.qc.ca/fr/document/lc/A-2.1", checked: "2026-12-07"}
  - id: notice-of-intent
    kind: term
    en: {full: "notice of intent", definition: "A notice that tells a party, before an adverse decision, of the intended decision, its grounds and the complaints against it, with a time to respond."}
    fr: {full: "préavis", definition: "Avis qui informe une partie, avant une décision défavorable, de la décision envisagée, de ses motifs et des plaintes qui la visent, avec un délai pour répondre."}
    source: {name: "FPSOT case specification, CAS-066, after article 5 of the Loi sur la justice administrative; French form to confirm, see decision 5", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: exhibit
    kind: term
    en: {full: "exhibit", definition: "A document of a case, kept as a reference with its versions, its renditions, its provenance and a log of each disclosure."}
    fr: {full: "pièce", definition: "Document d’une affaire, gardé comme référence avec ses versions, ses versions dérivées, sa provenance et un journal de chaque communication."}
    source: {name: "FPSOT case specification, CAS-070; French form to confirm, see decision 4", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: redaction
    kind: term
    en: {full: "redaction", definition: "The removal of a protected part from a copy of a document, with its basis and its author, while the original stays whole."}
    fr: {full: "caviardage", definition: "Retrait d’une partie protégée d’une copie d’un document, avec son motif et son auteur, pendant que l’original reste entier."}
    source: {name: "FPSOT case specification, CAS-074; French form to confirm in the GDT", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: disclosure
    kind: term
    en: {full: "disclosure", definition: "The act of giving a participant an exhibit or a rendition of it, which the case logs with the instant, the channel and the actor."}
    fr: {full: "communication", definition: "Fait de remettre à un participant une pièce ou une version dérivée de celle-ci, que l’affaire consigne avec l’instant, le canal et l’auteur."}
    source: {name: "FPSOT case specification, CAS-073; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: working-note
    kind: term
    en: {full: "working note", definition: "A note of staff on a case, which is not an exhibit and reaches no participant unless someone promotes it."}
    fr: {full: "note de travail", definition: "Note du personnel sur une affaire, qui n’est pas une pièce et ne parvient à aucun participant à moins d’être versée comme pièce."}
    source: {name: "FPSOT case specification, CAS-077; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: recusal
    kind: term
    en: {full: "recusal", definition: "The withdrawal of a person from a case for a ground that could bias the decision, which the person declares or a party requests."}
    fr: {full: "récusation", definition: "Retrait d’une personne d’une affaire pour un motif qui pourrait biaiser la décision, qu’elle déclare elle-même ou qu’une partie demande."}
    source: {name: "Loi sur la justice administrative, articles 143 and 144, read at LégisQuébec, current to 2026-10-15", url: "https://www.legisquebec.gouv.qc.ca/fr/document/lc/J-3", checked: "2026-12-07"}
  - id: independent-review
    kind: term
    en: {full: "independent review", definition: "A review that no person who took part in the decision under review may handle or decide."}
    fr: {full: "révision indépendante", definition: "Révision qu’aucune personne ayant pris part à la décision en cause ne peut traiter ni trancher."}
    source: {name: "FPSOT case specification, CAS-056; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: designated-representative
    kind: term
    en: {full: "designated representative", definition: "A person whom a body designates to act for a party who cannot take part alone, such as a minor."}
    fr: {full: "représentant désigné", definition: "Personne qu’un organisme désigne pour agir pour une partie qui ne peut participer seule, comme une personne mineure."}
    source: {name: "Immigration and Refugee Protection Act, section 167(2), read in English; French form to confirm against the French text", url: "https://laws-lois.justice.gc.ca/eng/acts/I-2.5/FullText.html", checked: "2026-12-07"}
  - id: accommodation-request
    kind: term
    en: {full: "accommodation request", definition: "A request of a participant for a measure that removes a barrier, recorded with the category of need and never with a diagnosis."}
    fr: {full: "demande d’accommodement", definition: "Demande d’un participant pour une mesure qui lève un obstacle, consignée avec la catégorie de besoin et jamais avec un diagnostic."}
    source: {name: "FPSOT case specification, CAS-057, after the mesures d'accommodement raisonnables of the Québec act on the rights of disabled persons, article 26.5", url: "https://www.legisquebec.gouv.qc.ca/fr/document/lc/E-20.1", checked: "2026-12-07"}
  - id: hearing
    kind: term
    en: {full: "hearing", definition: "A sitting at which a body hears the participants of one or more cases, in one or more sessions."}
    fr: {full: "audience", definition: "Séance où un organisme entend les participants d’une ou de plusieurs affaires, en une ou plusieurs séances."}
    source: {name: "Loi sur la justice administrative, article 10, read at LégisQuébec, current to 2026-10-15", url: "https://www.legisquebec.gouv.qc.ca/fr/document/lc/J-3", checked: "2026-12-07"}
  - id: hearing-session
    kind: term
    en: {full: "session", definition: "One sitting of a hearing, whose time and place are a booking of the appointments specification."}
    fr: {full: "séance", definition: "Une réunion d’une audience, dont l’heure et le lieu sont un rendez-vous de la spécification sur les rendez-vous."}
    source: {name: "FPSOT case specification, CAS-091; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: hearing-policy
    kind: term
    en: {full: "hearing policy", definition: "The hearing values of a profile: the publicity by default, the formats, who chooses the format, the recording and the statement of orders."}
    fr: {full: "politique d’audience", definition: "Valeurs d’audience d’un profil : la publicité par défaut, les modes, qui choisit le mode, l’enregistrement et la mention des ordonnances."}
    source: {name: "FPSOT case specification, CAS-092; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: in-camera
    kind: term
    en: {full: "in camera", definition: "Said of a hearing or part of it that takes place without the public."}
    fr: {full: "huis clos", definition: "Se dit d’une audience, ou d’une partie de celle-ci, qui se tient sans le public."}
    source: {name: "Loi sur la justice administrative, article 10, read at LégisQuébec, current to 2026-10-15", url: "https://www.legisquebec.gouv.qc.ca/fr/document/lc/J-3", checked: "2026-12-07"}
  - id: adjournment
    kind: term
    en: {full: "adjournment", definition: "The putting off of a session of a hearing to a later session, with who asked and why."}
    fr: {full: "ajournement", definition: "Report d’une séance d’audience à une séance ultérieure, avec la personne qui l’a demandé et le motif."}
    source: {name: "FPSOT case specification, CAS-097; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: confidentiality-order
    kind: term
    en: {full: "confidentiality order", definition: "An order that restricts the publicity of a hearing, of a record, of an exhibit or of an identity, with its ground."}
    fr: {full: "ordonnance de confidentialité", definition: "Ordonnance qui restreint la publicité d’une audience, d’un dossier, d’une pièce ou d’une identité, avec son motif."}
    source: {name: "FPSOT case specification, CAS-094; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: case-link
    kind: term
    en: {full: "case link", definition: "A typed and append-only link from one case to another case, here or at another body."}
    fr: {full: "lien entre affaires", definition: "Lien typé, en ajout seul, d’une affaire vers une autre affaire, ici ou dans un autre organisme."}
    source: {name: "FPSOT case specification, CAS-100; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: batch-review
    kind: term
    en: {full: "batch review", definition: "A search for every case that a rule version, a decision type or a defect touched, with one review task for each case found, in a new linked review case when a decision record decided it."}
    fr: {full: "révision en lot", definition: "Recherche de chaque affaire qu’une version de règles, un type de décision ou un défaut a touchée, avec une tâche de révision pour chaque affaire trouvée, dans une nouvelle affaire de révision liée quand un enregistrement de décision l’a tranchée."}
    source: {name: "FPSOT case specification, CAS-106; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: full-grant-outcome
    kind: term
    en: {full: "full-grant outcome", definition: "An outcome of a decision type that grants in full what the party asked; every other result is adverse."}
    fr: {full: "issue d’acceptation totale", definition: "Issue d’un type de décision qui accorde entièrement ce que la partie a demandé; tout autre résultat est défavorable."}
    source: {name: "FPSOT case specification, CAS-066, after APP-032; French form to confirm, see decision 13", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: review-case
    kind: term
    en: {full: "review case", definition: "A new case that reviews, reconsiders, revises or appeals a decision of an earlier case, linked to that case and to the decision record under challenge."}
    fr: {full: "affaire de révision", definition: "Nouvelle affaire qui révise, réexamine ou porte en appel une décision d’une affaire antérieure, liée à cette affaire et à l’enregistrement de la décision en cause."}
    source: {name: "FPSOT case specification, CAS-101 and CAS-106; French form to confirm, see decision 14", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
  - id: time-to-respond
    kind: term
    en: {full: "time to respond", definition: "A clock that a participant owes, such as the time to answer a notice of intent or a request for information."}
    fr: {full: "délai de réponse", definition: "Décompte que doit un participant, comme le délai pour répondre à un préavis ou à une demande de renseignements."}
    source: {name: "FPSOT case specification, CAS-038, CAS-066 and CAS-075; French form to confirm", url: "https://github.com/fpsot-org/fpsot-spec-case", checked: "2026-12-08"}
```
