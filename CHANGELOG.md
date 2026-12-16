# Changelog

All notable changes to this specification are listed here.
The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2026-12-16

### Changed (breaking)

- CAS-110: the instant in `authorityCheckedAt` of each acting party must not be later than the act, under APP-070, and `examples/check-examples.py` refuses one that is. An acting party checked after its act, which the check accepted, is now refused. The fixtures of seven examples reused one acting party for acts of several dates; each now gives the instant of its own act.
- CAS-040: when a case that an application opened closes without a decision and its file closes with it, the file moves under APP-030 and APP-039, with its own `closureReason`, never the reason of the case. While its file is open, a case closes as `no-further-action` or `agreement` only when the file moves with it: to `closed` for a reason of APP-039, to `decided` on a decision record, or to `withdrawn`; an agreement never closes the file. A ground outside APP-039, such as a matter that became moot, needs a decision record. A case service of release 0.1.0 that closed such a case and left its file open no longer conforms. An informative table shows how the reasons of `case-closure-reasons` meet the `FileClosureReason` of applications v0.3.0, in both directions.
- CAS-110: a caller may not know of a case when the authorization engine allows it no read of that case. A caller that may read the case gets `403 Forbidden` for an act that it may not do, such as a party whose own case refuses one act. A case service of release 0.1.0 that answered `404 Not Found` to such a caller no longer conforms.

### Changed

- CAS-065: the deemed decision that the deploying body records sets `deemed` to `true`, under DEC-049 of decisions v0.3.0. A decision link copies that mark in the new slot `DecisionLink.deemed`, and the event `org.fpsot.case.decision.linked` carries it in the optional `deemed`. A link marked `deemed` is of the deemed decision type of a clock of the case that expired with a deemed effect before the link, and is `decided`. The link of `examples/french-silence-clock/` and its event now carry the mark.
- CAS-111 and CAS-073: the class `AccessEvent` is a view of the access event of OBS-042, and its `purpose` is the code that the event carries in `org.fpsot.purpose`. The visibility classes of an exhibit are the shared code list `VisibilityClass` of the data types model, and REG-070 alone says what each means.
- The model no longer defines its own `VisibilityClass`, and uses the shared definition of the data types model instead (DAT-090). The codes are the same. `JurisdictionCode`, `ProfileSource` and `LegalSource` also come from the data types model now: `ProfileSource.url` is optional, `ProfileSource.date` any non-empty text and `LegalSource` gains an optional `citation`, so every record that was valid stays valid.
- The model imports release v0.2.0 of the data types model, release v0.3.0 of the decisions model, release v0.1.2 of the party model, release v0.3.0 of the applications model and release v0.2.0 of the appointments model; their copies replace the files in `model/imports/` unchanged.
- The `examples` job of the continuous integration installs its tools with the action `setup-example-tools` of `fpsot-org/GitHub-Actions`, and `examples/test-examples.sh` validates the examples and the profiles against the LinkML model and checks the concept schemes with rdflib. With `FPSOT_EXAMPLE_TOOLS=required`, which that action sets, a missing LinkML, rdflib or pyshacl fails the run instead of skipping a step.
- The pages cite applications v0.3.0, appointments v0.2.0, decisions v0.3.0, data types v0.2.0 and data models v0.1.2.
- The model is version 0.2.0.

### Added

- Checks of the deemed mark of CAS-065 and of the instant of the authority check of CAS-110, with 4 broken copies in `examples/test-examples.sh`. The accepted copy of a waived notice of intent moves the authority check of its link with the link.
- The slot `CaseContainer.applicationFiles`, which carries the application files that opened cases, as the applications service holds them. The example `examples/batch-review/` now carries the files of its three cases that applications opened: two `decided` on the decision records of their cases, and one `closed` as `inadmissible` with its basis when its case closed as `no-further-action`.
- The check of the file move of CAS-040, with 3 broken copies and 1 accepted copy in `examples/test-examples.sh`: a case closed for no further action whose file stays open, a file closed with the reason of the case, an agreement that closes the file, and a file withdrawn when its case closes.

## [0.1.1] - 2026-12-15

### Fixed

- Document history: the 0.1.0 row of every page gives its release date, 2026-12-08, in place of "Unreleased".
- The archived copy of the Act respecting access to documents held by public bodies (A-2.1) is the capture of 2026-09-18: the later capture replays as a refused page.

## [0.1.0] - 2026-12-08

### Added

- Scope, conformance classes, legal status, owners of the parts and conformance CAS-001 to CAS-006: the cases that a public body handles, in any domain and any channel, whatever opened them; the classes `case-service`, `front-end`, `profile` and `operator`; no claim that a case, a clock or a hearing meets a law; each part taken from the specification that owns it; pinned versions; suites that check output only.
- Jurisdiction profiles CAS-010 to CAS-014: profile files with sources marked read or to be verified; dated values and profile versions; no calendar, counting rule, regime, expiry effect, representation rule, hearing policy, confidentiality scheme or redaction basis in the core; calendars of the applications profiles by reference, never copied; a referral to a person when a value is missing; core defaults of no expiry effect, exhibits in the class `agency` until a recorded change widens it, the four visibility classes of REG-070, a warning on duplicates and working notes that are not exhibits. Profiles `core`, `ca-federal` (Interpretation Act, Baker, Federal Courts Act, SOR/2025-272, Immigration and Refugee Protection Act, Social Security Tribunal Regulations, 2022, Employment Insurance Act, Privacy Act and Access to Information Act with the deemed refusal of an access request, Library and Archives of Canada Act, Official Languages Act, Accessible Canada Act, and the federal security categories to be verified) and `ca-qc` (Loi sur la justice administrative with both regimes, the rules of the Tribunal administratif du Québec to be verified, Loi d'interprétation, access act, archives act, Charter of the French language, Loi sur le Barreau, act on the rights of disabled persons) in `profiles/`.
- Case types CAS-020 to CAS-024: versioned case types of each body, in the status `draft`, `active` or `retired`; regimes, roles, exhibit kinds, task types, clocks, decision types with their full-grant outcomes, hearing policy, confidentiality level, retention, the roles that the class `restricted` reaches and the time without acts before a stall as data; the version kept by each case, and recorded migrations; service standards by start event, stop event and target.
- Cases and states CAS-030 to CAS-042: six core states with sub-states; the moves and their history; decided only through a decision record; coded closures with a notice; reopenings that keep the closure; a reference under APP-045 that never replaces the reference of the application; one owner at all times; the stalled flag, raised when no task or clock moves a case, when no act occurs for the time of its case type, when every open task is overdue, or when a suspension outlives the time to respond of its request or task; milestones and the first act of staff; one case per application, handoff `case` and the application as status channel until its decision, with the clocks of the file kept on the file and referenced by the case; a status projection with a closed list for other cases; contributions, history and export for a party.
- Participants CAS-050 to CAS-057: participants as roles of parties and staff with periods; a concept scheme of 17 roles; representation with its basis, category and scope, under the representation rule of the profile; designated representatives; recusal records; denial of acts by a recused person; independence of review that covers every staff role of the earlier case and each person on the decision record under review, and blocks both their assignment and their acts; accommodation requests with no diagnosis.
- Clocks and deadlines CAS-060 to CAS-067: the clock of APP-054 with scope, debtor, legal source and expiry effect; deadlines from calendars of profiles under APP-055, or set by a person after a referral; suspensions with reason, cause and notice, which end by a resume or by a stop with its cause; extensions with legal source, cap and notice; no running during a suspension; expiry that states the effect of the profile and never decides, at that instant or later, with the deemed decision type named by the clock; recourse deadlines read from the notice; adversity derived from the result kind and the full-grant outcomes, as APP-032 does; the notice of intent with its response clock; clocks that depend on a linked case.
- Exhibits CAS-070 to CAS-078: exhibits as references with versions and SHA-256 digests; provenance, including the system and version of machine output; attachments of applications by reference; visibility classes of REG-070 that limit who may receive each exhibit or rendition, and a log of each disclosure; redactions as renditions that keep the original; evidence relied on, read from the input facts of the decision record, that each party saw, and in time to answer it after a notice of intent or where the regime gives that chance; submissions as exhibits; working notes apart; exclusion that keeps the exhibit in the record.
- Tasks CAS-080 to CAS-084, with requests for information as tasks in a case that no application opened; hearings CAS-090 to CAS-098; case links CAS-100 to CAS-106, where a batch review opens a new linked review case for each decided case and never reopens it; access, confidentiality and retention CAS-110 to CAS-116; and interfaces, events and conformance CAS-120 to CAS-127, with nineteen CloudEvents types whose data names the actor by an opaque id and a role, and their schemas in `registry/events/`.
- Informative pages on the alignment with the Dutch ZGW interfaces, CMMN 1.1, the hearing service and case links of HM Courts and Tribunals Service, OASIS Electronic Court Filing 5.01, CCCEV 2.2.0, GovStack Workflow 1.0.1, Démarche Numérique and the court case integration of British Columbia; and on questions for counsel.
- The LinkML model `model/case.yaml`, which imports the data types, decisions, party, applications and appointments models; eight concept schemes in `vocabularies/`, each with its Turtle source, its JSON-LD and CSV files generated from it, and a note that says whether a minor release can add concepts; `vocabularies/check-scheme.py` is an unchanged copy of the checker of the vocabularies specification v0.1.0.
- The state diagrams of a case and of a clock in `diagrams/`, in English and French.
- Synthetic examples in `examples/`: the cancellation of a pleasure craft license after a notice of intent; a case that an application opened, with a request for information that suspends its clock; a hearing of a tribunal with sessions as bookings, interpretation, an order in camera, a sound recording, an adjournment and a recusal; a revision case that refuses the member who decided the source; a French-style silence clock under a comparison profile; a redacted exhibit and a hold that blocks disposal; a batch review that opens linked review cases; stalled cases, among them a request for information that gets no answer, and a change of owner. A check, its test of 104 broken copies and 5 accepted copies, and scenarios in English and French run in the `examples` job of the continuous integration.
- Comparison data with international rows and rows for Canada, Québec and France.
- How-to guide that takes a program through the specification.

### Known gaps

- The model imports applications v0.1.1, as the appointments model that it also imports does, so its copy does not yet hold the handoff kind `case` of applications v0.2.0 (APP-101); both move together in a later release.
- A request for information of APP-050 needs an application file, so a case that no application opened has no request of its own in this release; a task of CAS-083 records such a request. A later release of the applications specification may add a case to `InformationRequest`, which a later release of this specification would then reuse.
- The applications model counts deadlines in days, so a period in months is a missing value that a person sets.
- The federal security categories and their mapping, the rules of procedure of the Tribunal administratif du Québec and every French article are to be verified.
- The federal calendar of the applications profile holds the national holidays only, so each federal deadline is a referral to a person until a body publishes the calendar of its place.
- A package to transfer a case between bodies is out of scope.
- Several archived copies of the federal and Québec texts are older than the text read, and no later copy exists; the references and the profiles say so for each one.
- The `examples` job installs neither LinkML nor rdflib, so the continuous integration runs neither `linkml-validate` nor the checks of the concept schemes; `examples/test-examples.sh` runs both where they are installed.

[Unreleased]: https://github.com/fpsot-org/fpsot-spec-case/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/fpsot-org/fpsot-spec-case/compare/v0.1.1...v0.2.0
[0.1.1]: https://github.com/fpsot-org/fpsot-spec-case/compare/v0.1.0...v0.1.1
[0.1.0]: https://github.com/fpsot-org/fpsot-spec-case/releases/tag/v0.1.0
