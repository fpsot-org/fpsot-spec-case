# language: en
# SPDX-License-Identifier: Community-Spec-1.0
# Scenarios of the FPSOT case specification (CAS-124), on the synthetic files of examples/.
# Each scenario states its dates, its states and its references, and the French version holds the
# same steps with the same quoted values (TST-032).
Feature: Keep the case that a public body handles, from its opening to its closure

  @CAS-066 @CAS-013 @CAS-075 @CAS-034
  Scenario: A pleasure craft license is canceled after a notice of intent and 30 days for representations
    Given the case type "pleasure-craft-license-cancellation" version "1.0.0" under the profile "ca-federal"
    And the case "7KQ2-M9PX-X" opened on the body's own motion on "2026-10-26T14:00:00Z"
    When the body sends a notice of intent with the report "E-1" and the register extract "E-2" on "2026-11-02T15:00:00Z"
    Then the clock "representations" starts, and a person sets its deadline "2026-12-02" because the calendar "ca-federal-national" is incomplete
    When the license holder sends representations "E-4" on "2026-11-20T18:30:00Z"
    And the clock expires on "2026-12-03T05:00:00Z" with the effect "none"
    Then the decision record links to the case on "2026-12-04T15:00:00Z" relying on "E-1", "E-2" and "E-4"
    And the decision is adverse, since its outcome "cancelled" is not a full grant
    And the case closes with the reason "decided" and the notice "E-5"

  @CAS-040 @CAS-062 @CAS-064 @CAS-057
  Scenario: An application opens a case, and a request for information suspends its clock
    Given the application "H3XW-7R5D-K" that opened the case "Q4TN-8V2C-2" on "2026-10-05T13:00:00Z"
    And the clock "case-assessment" of 60 days on the calendar "ca-qc", while the file keeps its own clock "decision-standard"
    When the body opens a request for information on "2026-10-15T14:00:00Z" and sends the notice "P-2" by "email"
    Then the clock is "suspended" with the reason "information-requested"
    When the applicant replies on "2026-10-29T15:00:00Z"
    Then the clock resumes, and its deadline moves from "2026-12-04" to "2026-12-18"
    And the applicant sees the label "in-progress" with the expected date "2026-12-18" of the clock of the file

  @CAS-091 @CAS-093 @CAS-094 @CAS-095 @CAS-097 @CAS-098 @CAS-054
  Scenario: A tribunal hears a case in camera, with interpretation, an adjournment and a sound recording
    Given the case "R8VK-3T6A-5" under the hearing policy "taq-hearing", whose hearings are "public" by default
    And the member "membre-0044" declares a recusal on "2026-10-08T13:00:00Z", and "membre-0158" takes the case
    When the member orders the hearing "in-camera" on "2026-10-28T13:35:00Z"
    And the first session is adjourned with the reason "witness-unavailable"
    And the second session is held on "2026-11-12T14:00:00Z" with interpretation from "en" to "fr"
    Then the hearing is "private", and its recording "T-5" is an exhibit
    And the decision of "2026-11-30T15:00:00Z" states the order

  @CAS-056 @CAS-101 @CAS-102
  Scenario: A revision case refuses the member who made the decision under review
    Given the closed case "M2HD-9K4F-=" decided by "membre-0158" on "2026-09-15T14:00:00Z"
    When the applicant asks for its revision on "2026-11-19T20:00:00Z"
    Then a new case "W5PJ-2N7B-P" opens with a link "revision-of" to the decision under review
    And the assignment of "membre-0158" is refused with the ground "took-part-in-decision-under-review"
    And "membre-0233" takes the case, while the source case stays "closed"
    And neither "membre-0158" nor "membre-0377", whom the decision record names, may act on the new case

  @CAS-065 @CAS-013
  Scenario: A French-style silence clock expires with deemed acceptance, as a comparison
    Given the case "F7NC-4X9M-9" under the comparison profile "fr-comparison"
    And the clock "silence" of "P2M", whose deadline a person sets to "2026-11-07"
    When the clock expires on "2026-11-07T23:00:00Z"
    Then the event states the effect "deemed-acceptance", and holds no decision
    And staff link the decision record that the body made on "2026-11-10T09:00:00Z"

  @CAS-074 @CAS-073 @CAS-115 @CAS-116
  Scenario: A redacted exhibit goes to a third party, and a hold blocks disposal
    Given the closed case "K6TR-3W8E-3" whose schedule allows disposal from "2026-12-01"
    When an access request places a hold "access-request" on "2026-11-15T14:00:00Z"
    And staff disclose the witness statement "C-2" in a rendition with the redaction "third-party-personal-information"
    Then the original version of "C-2" stays in the record
    And the case is not disposed of while the hold is open

  @CAS-106 @CAS-105 @CAS-101 @CAS-035
  Scenario: A batch review opens one review task for each case touched by a faulty rule version
    Given three cases touched by the rule version "example-benefit-rules-2026.03"
    And the cases "A1B2-C3D4-0" and "E5F6-G7H8-V" were decided, and the case "J9K0-M1N2-K" closed with the reason "no-further-action"
    When the body opens a batch review on "2026-12-01T14:00:00Z"
    Then the decided cases stay "closed", and the new cases "P8RW-4KDA-H" and "T3MV-9QHX-W" open with a link "reconsideration-of"
    And the case "J9K0-M1N2-K" reopens with the reason "batch-review" and keeps its closure
    And each case found gets its own task "review-decision"

  @CAS-038 @CAS-037
  Scenario: A case that nothing moves is flagged stalled, and a new owner ends a stall
    Given the case "S4QD-8N2T-R" with no open task and no running clock
    Then it carries the flag "stalled"
    Given the case "V7XQ-1P5Z-X" flagged "stalled" in the queue "renouvellements"
    When the team lead gives it to "agent-renouvellement-0450" on "2026-11-25T14:00:00Z" with the reason "reassigned-after-stall"
    And a task "assess-renewal" opens
    Then the flag is cleared on "2026-11-25T14:05:00Z"

  @CAS-038 @CAS-083 @CAS-062
  Scenario: A request for information in a case opened on the body's own motion gets no answer
    Given the case "N3KD-7WQ2-W" opened on the body's own motion on "2026-10-13T13:00:00Z"
    When the body opens the task "request-information" with the request "I-1" on "2026-10-16T14:00:00Z"
    Then the clock "inspection-standard" is "suspended" with the cause "request"
    When the clock "information-response" expires on "2026-11-03T05:00:00Z" with no reply
    Then the case carries the flag "stalled", although its task is still open

  @CAS-110 @CAS-111
  Scenario: A read by staff with no role leaves an access event, and a hidden case answers 404
    Given the case "K6TR-3W8E-3" and the staff member "agent-plaintes-0999", who holds no role on it
    When that staff member reads the case for the purpose "quality-review"
    Then an access event records the purpose "quality-review" and the flag "holdsRoleOnCase" set to "false"
    When a caller who may not know of the case asks for it
    Then the service answers "404 Not Found", and never "403 Forbidden"
