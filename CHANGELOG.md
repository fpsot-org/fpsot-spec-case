# Changelog

All notable changes to this specification are listed here.
The format follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

The first release, 0.1.0, will hold the entries below.

### Added

- Scope, conformance classes, legal status, owners of the parts and conformance CAS-001 to CAS-006: the cases that a public body handles, in any domain and any channel, whatever opened them; the classes `case-service`, `front-end`, `profile` and `operator`; no claim that a case, a clock or a hearing meets a law; each part taken from the specification that owns it; pinned versions; suites that check output only.
- Jurisdiction profiles CAS-010 to CAS-014: profile files with sources marked read or to be verified; dated values and profile versions; no calendar, counting rule, regime, expiry effect, representation rule, hearing policy, confidentiality scheme or redaction basis in the core; calendars of the applications profiles by reference, never copied; a referral to a person when a value is missing; core defaults of no expiry effect, exhibits visible to the agency only, the four visibility classes of REG-070, a warning on duplicates and working notes that are not exhibits. Profiles `core`, `ca-federal` (Interpretation Act, Baker, Federal Courts Act, SOR/2025-272, Immigration and Refugee Protection Act, Social Security Tribunal Regulations, 2022, Employment Insurance Act, Privacy Act, Access to Information Act, Library and Archives of Canada Act, Official Languages Act, Accessible Canada Act, and the federal security categories to be verified) and `ca-qc` (Loi sur la justice administrative with both regimes, the rules of the Tribunal administratif du Québec to be verified, Loi d'interprétation, access act, archives act, Charter of the French language, Loi sur le Barreau, act on the rights of disabled persons) in `profiles/`.
- Case types CAS-020 to CAS-024: versioned case types of each body, in the status `draft`, `active` or `retired`; regimes, roles, exhibit kinds, task types, clocks, decision types, hearing policy, confidentiality level and retention as data; the version kept by each case, and recorded migrations; service standards by start event, stop event and target.
- Cases and states CAS-030 to CAS-042: six core states with sub-states; the moves and their history; decided only through a decision record; coded closures with a notice; reopenings that keep the closure; a reference under APP-045 that never replaces the reference of the application; one owner at all times; the stalled flag; milestones and the first act of staff; one case per application, handoff `case` and the application as status channel until its decision; a status projection with a closed list for other cases; contributions, history and export for a party.
- Participants CAS-050 to CAS-057: participants as roles of parties and staff with periods; a concept scheme of 17 roles; representation with its basis, category and scope, under the representation rule of the profile; designated representatives; recusal records; denial of acts by a recused person; independence of review that blocks assignment; accommodation requests with no diagnosis.
- Clocks and deadlines CAS-060 to CAS-067: the clock of APP-054 with scope, debtor, legal source and expiry effect; deadlines from calendars of profiles under APP-055, or set by a person after a referral; suspensions with reason, cause and notice; extensions with legal source, cap and notice; no running during a suspension; expiry that states the effect of the profile and never decides; recourse deadlines read from the notice; the notice of intent with its response clock; clocks that depend on a linked case.
- Exhibits CAS-070 to CAS-078: exhibits as references with versions and SHA-256 digests; provenance, including the system and version of machine output; attachments of applications by reference; visibility classes of REG-070 and a log of each disclosure; redactions as renditions that keep the original; evidence relied on that each party saw; submissions as exhibits; working notes apart; exclusion that keeps the exhibit in the record.
- Tasks CAS-080 to CAS-084, hearings CAS-090 to CAS-098, case links CAS-100 to CAS-106, access, confidentiality and retention CAS-110 to CAS-116, and interfaces, events and conformance CAS-120 to CAS-127, with eleven CloudEvents types and their schemas in `registry/events/`.
- Informative pages on the alignment with the Dutch ZGW interfaces, CMMN 1.1, the hearing service and case links of HM Courts and Tribunals Service, OASIS Electronic Court Filing 5.01, CCCEV 2.2.0, GovStack Workflow 1.0.1, Démarche Numérique and the court case integration of British Columbia; and on questions for counsel.
- The LinkML model `model/case.yaml`, which imports the data types, decisions, party, applications and appointments models; eight concept schemes in `vocabularies/`.
- The state diagrams of a case and of a clock in `diagrams/`, in English and French.
- Synthetic examples in `examples/`: the cancellation of a pleasure craft license after a notice of intent; a case that an application opened, with a request for information that suspends its clock; a hearing of a tribunal with sessions as bookings, interpretation, an order in camera, a sound recording, an adjournment and a recusal; a revision case that refuses the member who decided the source; a French-style silence clock under a comparison profile; a redacted exhibit and a hold that blocks disposal; a batch review; a stalled case and a change of owner. A check, its test of 82 broken copies and 4 accepted copies, and scenarios in English and French run in the `examples` job of the continuous integration.
- Comparison data with international rows and rows for Canada, Québec and France.
- How-to guide that takes a program through the specification.

### Known gaps

- Applications v0.2.0, which adds the handoff kind `case` to APP-101, is not released yet; `model/imports/applications.yaml` is the copy of v0.1.1 until it is.
- A request for information of APP-050 needs an application file, so a case that no application opened has no request of its own in this release; a task of CAS-083 records such a request.
- The applications model counts deadlines in days, so a period in months is a missing value that a person sets.
- The federal security categories and their mapping, the rules of procedure of the Tribunal administratif du Québec and every French article are to be verified.
- The federal calendar of the applications profile holds the national holidays only, so each federal deadline is a referral to a person until a body publishes the calendar of its place.
- A package to transfer a case between bodies is out of scope.
