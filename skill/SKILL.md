---
name: fpsot-case
description: Case handling rules for FPSOT software. Use when writing or reviewing code that defines case types, opens, moves, assigns, suspends, closes or reopens cases, sets or changes the owner of a case, runs the clocks and deadlines of a case, sends a notice of intent, records participants, representation, recusal or accommodation, keeps exhibits, their versions, redactions and disclosures, adds tasks, records hearings and their sessions, links cases for reviews, appeals or merges, runs batch reviews, places holds, logs staff reads, or emits case events.
---

# FPSOT case

Summary of the FPSOT case specification. It adds no rules of its own.
The spec text in `spec/` wins on any difference. Each line cites its requirement ID.
The model is `model/case.yaml`; concept schemes are in `vocabularies/`, profiles in `profiles/`, event schemas in `registry/events/`; `examples/check-examples.py` checks the examples in `examples/`.

Each line keeps the strength of its rule: "must" and "must not" are MUST and MUST NOT, "should" and "should not" are SHOULD and SHOULD NOT, "may" is MAY.

Other specs own dates and identifiers (DAT), parties and roles (DMO), reference numbers, clocks, calendars, requests for information, representation and status projections (APP), decision records and notices (DEC), bookings (APT), visibility classes and tombstones (REG), fee orders (FEE), seals (LOG), authorization (IAM), access and business events and legal holds (OBS), concept schemes (VOC), idempotency and events (API) and scenarios (TST). Cite them; never redefine them (CAS-004).

## Scope, roles and legal status

- Applies to software that keeps the cases of a public body, in any domain and channel, whatever opened them; engines, notations, form builders, the decision, intake, scheduling, money, the schedule, case transfer, court filing and document stores are out of scope (CAS-001).
- State your conformance classes: `case-service`, `front-end`, `profile`, `operator` (CAS-002).
- Never claim that a case, a clock or a hearing meets a law (CAS-003).
- Take each part from its owner (CAS-004); follow the pinned versions (CAS-005); suites check output only (CAS-006).

## Profiles

- Name the profiles of each case type; each is a `CaseProfile` in `profiles/`, sources marked read (with the date in force) or `to-be-verified`; a comparison profile never sits in `profiles/` (CAS-010).
- Every value cites a source of its profile; profiles have their own SemVer (CAS-011).
- Take calendars, counting rules, regimes, expiry effects, extension rules, representation rules, designated representatives, hearing policies, confidentiality schemes, order grounds and redaction bases from a profile; point to calendars of the applications profiles by pinned reference, never copy holidays (CAS-012).
- When a value is missing, such as an incomplete calendar or a period in months, do not compute: refer the deadline to a person, who sets it (CAS-013).
- `core` defaults: no expiry effect, exhibits in the class `agency` until a recorded change widens it, REG-070 classes as the confidentiality scheme, warn on duplicates, working notes are not exhibits; every case type names `core` (CAS-014).

## Case types

- A `CaseType` per kind of case of each body: code, SemVer, `draft`/`active`/`retired`, its profiles; only `active` opens a case (CAS-020).
- It states its regime, sub-states, allowed moves, roles, exhibit kinds, task types, clocks, decision types with their full-grant outcomes, confidentiality level and retention as data, plus its hearing policy, redaction bases, order grounds and the roles that `restricted` reaches when used; should state the time without acts before a stall (CAS-021).
- Regime `administrative` or `adjudicative`, with the regime rule of a profile that sets the notice of intent and independent review (CAS-022).
- A case keeps the version it opened on; a move to another version is a recorded migration (CAS-023).
- Should declare service standards as start event, stop event, target and share (CAS-024).

## Cases and states

- A `Case` holds its id, type and version, reference, handling body, named parties, opening cause, opened instant, state and history (CAS-030).
- States `open`, `in-progress`, `suspended`, `awaiting-decision`, `decided`, `closed`, with sub-states under them (CAS-031).
- Move only along the table of CAS-032, each move with instant, acting party and reason code (CAS-032).
- Never move a case to `decided` except on a decision record, never on a `referred` result; link records in `decisionLinks`, never hold reasons (CAS-033).
- Close with a coded reason and a notice exhibit; `decided` follows a decided move; a closed case is read-only; keep each closure (CAS-034).
- Reopen only from `closed` to `in-progress` with actor and reason, keeping the closure; never edit a decision record (CAS-035).
- Own reference under APP-045 and APP-046, no prefix; keep the application reference as a link, never replace it (CAS-036).
- Every case that is not closed has one owner: a person or a queue of a unit; each change is recorded (CAS-037).
- Flag `stalled` when nothing moves the case: no open task and no running or suspended clock; no act for the time of the case type; every open task past its due clock; or a suspension past the time to respond of its request or task. Clear it when none holds (CAS-038).
- Should record milestones as dated facts; must record the first act of staff (CAS-039).
- One case per submitted file; handoff kind `case`; the application stays the status channel until its decision, fed by case events; a clock that the file holds stays on the file, and the case references it by file and code, never copies it; in-case requests for information are `InformationRequest` of the file; a file that closes with its case moves under APP-030 and APP-039 with its own `closureReason`, never the reason of the case; a case closes as `no-further-action` or `agreement` only when its file moves to `closed` for an APP-039 reason, `decided` or `withdrawn`, and an agreement never closes the file (CAS-040).
- A case that no application opened has a `CaseStatusProjection` with a closed label list, `action-needed` when the party owes an act, no queue, sub-state, flag, owner, staff name or outcome (CAS-041).
- A party can submit exhibits and change contact data through any channel; record each receipt, while admission may be refused under CAS-078; should see its steps, deadlines and disclosed exhibits, and export its data (CAS-042).

## Participants

- Each role of a party or staff member is a `CaseParticipant` with a period; never delete one; authority comes from IAM (CAS-050).
- Roles come from the scheme `case-participant-roles`; the case type lists those it uses (CAS-051).
- A representative names its principal, its basis, category and scope, and follows APP-070 to APP-074; its category and paid status follow the representation rule of the profile (CAS-052).
- When a rule of the profile requires it, a designated representative holds the role before each hearing session or decision that the rule names (CAS-053).
- Record each recusal with person, ground, kind, instant and outcome (CAS-054).
- Deny every act by a person whose recusal took effect; refuse and record the assignment (CAS-055).
- When the regime asks, block the assignment of anyone who took part in the decision under review: every staff role of the earlier case and each person on the decision record and its review steps, which the link names; deny their acts on the review case through the authorization policy; record each refusal (CAS-056).
- Record accommodation requests with need category, measure, outcome and affected clocks, never a diagnosis; should respect them in notices and tasks (CAS-057).

## Clocks and deadlines

- Each clock follows APP-054, declared in a `CaseClockDefinition` with scope, debtor, legal source, expiry effect rule and, for a deemed effect, the deemed decision type (CAS-060).
- Compute deadlines from a calendar that a profile of the case type names, under APP-055; never in code; keep earlier deadlines (CAS-061).
- Each stop is a `Suspension` with reason, cause, cause id and notice; every `suspended` and `resumed` change matches one; only when allowed; a `request` cause names the APP request of the file or the request task (CAS-062).
- Each `Extension` has legal source, reason, decider, previous and new date, within the cap, with notice or decision record when the profile asks (CAS-063).
- No clock runs, starts or expires during a suspension, nor stops except at its end; each ending says resumed, or stopped with its cause, never a fake resume; after a pause, record a new deadline that counts the suspended days (CAS-064).
- On expiry, record a `ClockExpiry` and emit `clock.expired` with the effect of the profile; never create a decision, nor link one on your own, at expiry or later; the body records a deemed decision under DEC, marked `deemed` under DEC-049; a link copies that mark, follows the expiry of its clock and is `decided`; read recourse deadlines from the notice (CAS-065).
- Derive adversity from the result kind and the full-grant outcomes of the decision type, never from a flag; when the regime asks, record a `NoticeOfIntent` with grounds, complaints and a response clock, disclose them, and link no adverse decision before that clock ends (CAS-066).
- A clock may depend on an event of a linked case, naming the link and the event (CAS-067).

## Exhibits

- An `Exhibit` is a reference: number, kind of the case type, versions with address, SHA-256 digest and media type that never change (CAS-070).
- Record provenance; machine output names its system and version, and should link its known defects (CAS-071).
- An application attachment becomes an exhibit by reference to its attachment, version and digest, never a copy (CAS-072).
- One REG-070 visibility class per exhibit, and a log of each disclosure; disclose only to roles that the class reaches, or a rendition with its own class or a decision that allows it (CAS-073).
- A redaction is a new rendition with its own digest; the original stays; each redaction has place, author, instant and an allowed basis; never send the original to a third party or observer when a redacted rendition exists (CAS-074).
- An exhibit that a decision relies on, read from the input facts of the record, reached each affected party first, unless a recorded order withholds it; after a notice of intent, or when the regime gives the chance to comment, it reached them before a time to respond or a held session (CAS-075).
- Submissions are exhibits with their receipt instant (CAS-076).
- Working notes should stay `WorkingNote`, never reach anyone outside staff unless promoted (CAS-077).
- An excluded exhibit stays in the record, and no decision relies on it (CAS-078).

## Tasks

- A `CaseTask` has a type of the case type, an assignee, a state and an outcome code once completed (CAS-080).
- A task never decides (CAS-081).
- Staff may add discretionary task types any time, never unlisted types (CAS-082).
- Consultations should be tasks that record the opinion as an exhibit; should record each request of documents once; in a case that no application opened, a request for information is a request task with its request and reply as exhibits and a due clock that the participant owes (CAS-083).
- An engine may drive tasks; records stay complete without it (CAS-084).

## Hearings

- A `Hearing` names its cases, kind, status, format, publicity, sessions and languages, under a hearing policy of the profile (CAS-090).
- Each session that takes a room, panel or virtual point is an APT booking (CAS-091).
- The format comes from the policy; record who chose it and any override (CAS-092).
- Publicity follows the policy default; an order in camera or a decision makes each exception (CAS-093).
- Each `ConfidentialityOrder` has kind, scope, ground, orderer and instant; the decision states it when the policy says so (CAS-094).
- Record languages and each interpretation, naming the interpreter (CAS-095).
- Record attendance per participant per held session; an absence has no effect of its own (CAS-096).
- Record each postponement or adjournment with requester, reason and decider (CAS-097).
- Recordings, transcripts and minutes are exhibits; a held hearing names its recording when the policy asks (CAS-098).

## Case links

- Each relation is a typed `CaseLink` from `case-link-kinds`; never delete one (CAS-100).
- A review, reconsideration, appeal or revision is a new case linked to the earlier case and the decision under challenge; never reopen the source (CAS-101).
- A case of another body is named by an external identifier and scheme (CAS-102).
- A merged case closes as `merged`, links `merged-into` and stays retrievable (CAS-103).
- Should flag possible duplicates; never merge without a person who decides it (CAS-104).
- No case stands for an unnamed group; one event, record and notice per case (CAS-105).
- Should run batch reviews with one review task per case found; never reopen a decided case: open a new linked review case for it; review an undecided case in itself (CAS-106).

## Access, confidentiality and retention

- Ask the authorization engine on every request, deny by default, answer 404 for a case that the caller may not read and 403 for an act refused on a case it may read; record `authorityCheckedAt` no later than the act (CAS-110).
- Each read of a case or restricted exhibit by anyone but a party or its representative is an access event with purpose (`org.fpsot.purpose`) and whether the reader holds a role; `AccessEvent` is a view of OBS-042 (CAS-111).
- Each change, by anyone, is an event with its actor, by opaque id and role (CAS-112).
- Each case carries a confidentiality level from the scheme of its profiles (CAS-113).
- Record retention class, schedule rule, last closure, last document date and disposition; compute no schedule (CAS-114).
- A `Hold` has kind, source, placer and dates, and blocks disposal of the case and its exhibits (CAS-115).
- Destroy only after closure, when the schedule allows and no hold is open, with LOG-081 for sealed records and a tombstone (CAS-116).

## Interfaces, events and conformance

- `POST` with `Idempotency-Key` for each create and move, `If-Match` on changes, no `DELETE` of records (CAS-120).
- Send the nineteen CloudEvents types with subject the case id, ids, codes and instants only, and the actor by opaque id and role; the business event carries the same actor (CAS-121).
- Hand off decisions, fees, sessions and orders to their owners; never set their status (CAS-122).
- Should publish inflow, closures by reason, open cases and their age, time to first action and share within each standard (CAS-123).
- Suites hold case types, cases, participants, clocks, exhibits, tasks, hearings, links and scenarios in both languages (CAS-124); synthetic data only (CAS-125); adapters map each claimed rule (CAS-126); replacements pass the same suite (CAS-127).
