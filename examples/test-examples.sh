#!/usr/bin/env bash
# SPDX-License-Identifier: Apache-2.0
# Tests examples/check-examples.py: the repository passes, and each broken copy fails
# for the reason that its case names. Each case copies the files that the check reads,
# breaks one rule, and expects the check to report that rule. When linkml-validate is on
# the PATH, the examples and the profiles are also validated against the LinkML model.
set -uo pipefail
here=$(cd "$(dirname "$0")/.." && pwd)
check="$here/examples/check-examples.py"
fail=0
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

if ! python3 -I "$check" "$here"; then
  echo "FAIL: the repository itself does not pass"; fail=1
fi

if command -v linkml-validate >/dev/null 2>&1; then
  for f in "$here"/examples/*/case.json; do
    if ! out=$(linkml-validate -s "$here/model/case.yaml" -C CaseContainer "$f" 2>&1); then
      echo "FAIL: linkml-validate ${f#"$here"/}:"; echo "$out" | head -5; fail=1
    fi
  done
  for f in "$here"/profiles/*.yaml "$here"/examples/*/comparison-profile.yaml; do
    if ! out=$(linkml-validate -s "$here/model/case.yaml" -C CaseProfile "$f" 2>&1); then
      echo "FAIL: linkml-validate ${f#"$here"/}:"; echo "$out" | head -5; fail=1
    fi
  done
  [ $fail -eq 0 ] && echo "ok: linkml-validate accepts the examples and the profiles"
else
  echo "note: linkml-validate is not installed, so only the structural check runs"
fi

# setup_case NAME PYTHON: the script runs in a copy of the repository.
setup_case() {
  local name=$1 script=$2 dir="$tmp/$1"
  mkdir -p "$dir"
  cp -r "$here/model" "$here/profiles" "$here/registry" "$here/examples" "$here/vocabularies" "$dir/"
  (cd "$dir" && python3 -I -c "import json, yaml, copy
def rj(p): return json.load(open(p, encoding='utf-8'))
def wj(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), indent=2, ensure_ascii=False)
def ry(p): return yaml.safe_load(open(p, encoding='utf-8'))
def wy(p, d): yaml.safe_dump(d, open(p, 'w', encoding='utf-8'), allow_unicode=True, sort_keys=False)
LC, AC, TH = 'examples/license-cancellation/case.json', 'examples/application-case/case.json', 'examples/tribunal-hearing/case.json'
RC, FS, RE = 'examples/revision-case/case.json', 'examples/french-silence-clock/case.json', 'examples/redacted-exhibit/case.json'
BR, SC = 'examples/batch-review/case.json', 'examples/stalled-case/case.json'
QC, CF, CORE = 'profiles/ca-qc.yaml', 'profiles/ca-federal.yaml', 'profiles/core.yaml'
$script") || { echo "FAIL: case $name: the setup script failed"; fail=1; return 1; }
}

# case_fails NAME EXPECTED-REGEX PYTHON: the broken copy fails for the rule that the regex names.
case_fails() {
  local name=$1 want=$2 out
  setup_case "$name" "$3" || return
  if out=$(python3 -I "$check" "$tmp/$name" 2>&1); then
    echo "FAIL: case $name passed but should fail"; fail=1
  elif ! grep -qE -- "$want" <<<"$out"; then
    echo "FAIL: case $name failed for another reason:"; echo "$out" | head -5; fail=1
  else
    echo "ok: case $name fails"
  fi
}

# case_passes NAME PYTHON: the changed copy still passes, which shows that the check accepts it.
case_passes() {
  local name=$1 out
  setup_case "$name" "$2" || return
  if ! out=$(python3 -I "$check" "$tmp/$name" 2>&1); then
    echo "FAIL: case $name should pass:"; echo "$out" | head -5; fail=1
  else
    echo "ok: case $name passes"
  fi
}

# Review focus 1: a clock that moves in silence.
case_fails suspension-without-record 'with no suspension record: no clock stops in silence \(CAS-062\)' \
  'd = rj(AC); del d["cases"][0]["clocks"][0]["suspensions"]; wj(AC, d)'
case_fails suspension-without-reason 'reason is required in Suspension' \
  'd = rj(AC); del d["cases"][0]["clocks"][0]["suspensions"][0]["reason"]; wj(AC, d)'
case_fails suspension-without-notice 'records a suspension without the notice sent to the participants \(CAS-062\)' \
  'd = rj(AC); d["cases"][0]["clocks"][0]["suspensions"][0]["noticeExhibitId"] = "019d2a02-0700-7000-8000-0000000000ff"; wj(AC, d)'
case_fails suspension-not-allowed 'its case type does not allow suspension \(CAS-062\)' \
  'd = rj(AC); d["caseTypes"][0]["clocks"][0]["suspensionAllowed"] = False; wj(AC, d)'
case_fails clock-runs-during-suspension 'kept running during 14 suspended days.*\(CAS-064\)' \
  'd = rj(AC); k = d["cases"][0]["clocks"][0]; k["deadline"] = k["deadlineHistory"][0]; k["deadline"]["afterSuspensionIds"] = [k["suspensions"][0]["id"]]; wj(AC, d)'
case_fails deadline-ignores-suspension 'does not account for each ended suspension \(CAS-064\)' \
  'd = rj(AC); del d["cases"][0]["clocks"][0]["deadline"]["afterSuspensionIds"]; wj(AC, d)'
case_fails clock-stops-during-suspension 'stopped at 2026-10-20T14:00:00Z during a recorded suspension \(CAS-064\)' \
  'd = rj(AC); d["cases"][0]["clocks"][0]["history"]["changes"].insert(2, {"change": "stopped", "at": "2026-10-20T14:00:00Z"}); wj(AC, d)'
case_fails deadline-without-profile-calendar 'which no profile of its case type holds \(CAS-061\)' \
  'd = rj(AC); d["cases"][0]["clocks"][0]["deadline"]["computation"]["calendar"] = "ca-on"; wj(AC, d)'
case_fails deadline-on-incomplete-calendar 'which its profile marks incomplete: a person sets it \(CAS-013\)' \
  'd = rj(LC); k = d["cases"][0]["clocks"][0]; k["deadline"] = {"date": "2026-12-02", "recordedAt": "2026-11-02T15:00:00Z", "computation": {"calendar": "ca-federal-national", "calendarVersion": "0.1.0", "startDate": "2026-11-02", "periodDays": 30, "rawDate": "2026-12-02", "date": "2026-12-02"}}; wj(LC, d)'
case_fails deadline-neither-computed-nor-set 'neither computed on a calendar nor set by a person' \
  'd = rj(LC); del d["cases"][0]["clocks"][0]["deadline"]["referral"]; wj(LC, d)'
case_fails raw-date-wrong 'raw date that is not the start plus the period \(CAS-061, APP-055\)' \
  'd = rj(RC); d["cases"][1]["clocks"][0]["deadline"]["computation"]["rawDate"] = "2026-12-21"; wj(RC, d)'
case_fails extension-not-allowed 'its case type does not allow extension \(CAS-063\)' \
  'd = rj(LC); k = d["cases"][0]["clocks"][0]; k["extensions"] = [{"id": "019d2a01-0660-7000-8000-000000000001", "legalSource": {"uri": "https://gazette.gc.ca/rp-pr/p2/2025/2025-12-31/html/sor-dors272-eng.html"}, "reason": "party-request", "decidedBy": d["cases"][0]["stateHistory"][1]["actor"], "decidedAt": "2026-11-25T15:00:00Z", "previousDate": "2026-12-02", "newDate": "2026-12-09"}]; wj(LC, d)'
case_fails extension-beyond-cap 'is extended by more than the 90 days of its case type \(CAS-063\)' \
  'd = rj(TH); k = d["cases"][0]["clocks"][0]; x = {"id": "019d2a03-0660-7000-8000-000000000001", "legalSource": {"uri": "https://www.legisquebec.gouv.qc.ca/fr/document/lc/J-3#se:146"}, "reason": "complex-matter", "decidedBy": d["cases"][0]["stateHistory"][2]["actor"], "decidedAt": "2026-11-20T15:00:00Z", "previousDate": "2027-02-12", "newDate": "2027-06-12"}
k["extensions"] = [x]; k["deadlineHistory"] = [k["deadline"]]; k["deadline"] = dict(k["deadline"], date="2027-06-12", recordedAt="2026-11-20T15:00:00Z", extensionId=x["id"]); wj(TH, d)'
case_fails expiry-writes-a-decision 'is not a slot of ClockExpiry' \
  'd = rj(FS); d["cases"][0]["clocks"][0]["expiry"]["decisionRecordId"] = d["cases"][0]["decisionLinks"][0]["decisionRecordId"]; wj(FS, d)'
case_fails service-decides-at-expiry 'an expiry never decides \(CAS-065\)' \
  'd = rj(FS); c = d["cases"][0]; l = c["decisionLinks"][0]; l["linkedAt"] = "2026-11-07T23:00:00Z"; l["linkedBy"] = {"actorId": "svc-case", "role": "service", "subjectPartyId": l["linkedBy"]["subjectPartyId"], "assurance": "verified"}; wj(FS, d)'
case_fails expiry-effect-not-from-profile 'states the expiry effect deemed-acceptance, but its profile gives none \(CAS-065\)' \
  'd = rj(LC); k = d["cases"][0]["clocks"][0]; k["expiryEffect"] = "deemed-acceptance"; k["expiry"]["effect"] = "deemed-acceptance"; wj(LC, d)'
case_fails expiry-before-deadline 'expired before the end of its deadline' \
  'd = rj(LC); k = d["cases"][0]["clocks"][0]; k["expiry"]["at"] = "2026-11-25T05:00:00Z"; k["history"]["changes"][1]["at"] = "2026-11-25T05:00:00Z"; wj(LC, d)'

# Review focus 2: a case decided by the wrong path.
case_fails decided-without-decision-record 'moved to decided without a decision record of the result kind decided \(CAS-033\)' \
  'd = rj(LC); del d["cases"][0]["stateHistory"][3]["decisionRecordId"]; wj(LC, d)'
case_fails decided-on-a-referral 'moved to decided without a decision record of the result kind decided \(CAS-033\)' \
  'd = rj(LC); d["cases"][0]["stateHistory"][3]["resultKind"] = "referred"; wj(LC, d)'
case_fails adverse-without-notice-of-intent 'without the notice of intent that its regime asks for \(CAS-066\)' \
  'd = rj(LC); del d["noticesOfIntent"]; wj(LC, d)'
case_fails adverse-before-response-period 'before the time to respond to its notice of intent has ended \(CAS-066\)' \
  'd = rj(LC); d["cases"][0]["decisionLinks"][0]["linkedAt"] = "2026-11-25T15:00:00Z"; wj(LC, d)'
case_fails notice-without-complaints 'did not disclose E-1 to its addressee when it was sent \(CAS-066\)' \
  'd = rj(LC); d["exhibits"][0]["disclosures"][0]["at"] = "2026-11-03T15:00:00Z"; wj(LC, d)'
case_fails reviewer-took-part 'who took part in the decision under review \(CAS-056\)' \
  'd = rj(RC); p = copy.deepcopy(d["participants"][3]); p["id"] = "019d2a04-0500-7000-8000-0000000000aa"; p["actorId"] = "membre-0158"; d["participants"].append(p); wj(RC, d)'
case_fails assigned-after-refusal 'assigned membre-0158 after it refused that assignment' \
  'd = rj(RC); p = copy.deepcopy(d["participants"][3]); p["id"] = "019d2a04-0500-7000-8000-0000000000ab"; p["actorId"] = "membre-0158"; p["validity"]["start"] = "2026-11-22T14:00:00Z"; d["participants"].append(p); wj(RC, d)'
case_fails recused-member-acts 'acted on the case at 2026-10-08T14:00:00Z, after the recusal \(CAS-055\)' \
  'd = rj(TH); d["tasks"][0]["assigneeActorId"] = "membre-0044"; wj(TH, d)'
case_fails recused-member-keeps-role 'keeps the role member on the case after the recusal \(CAS-055\)' \
  'd = rj(TH); del d["participants"][4]["validity"]["end"]; wj(TH, d)'

# Review focus 3: evidence the party never saw.
case_fails relied-on-never-disclosed 'relies on the exhibit E-2, which the respondent never saw before the decision \(CAS-075\)' \
  'd = rj(LC); del d["exhibits"][1]["disclosures"]; wj(LC, d)'
case_fails relied-on-excluded 'relies on the excluded exhibit E-2 \(CAS-078\)' \
  'd = rj(LC); d["exhibits"][1]["exclusion"] = {"at": "2026-11-30T15:00:00Z", "by": d["cases"][0]["stateHistory"][1]["actor"], "reason": "obtained-unlawfully"}; wj(LC, d)'
case_fails redaction-replaces-original 'has a redacted rendition that replaces its original \(CAS-074\)' \
  'd = rj(RE); e = d["exhibits"][1]; e["versions"][0]["digest"] = e["renditions"][0]["digest"]; wj(RE, d)'
case_fails redaction-of-a-lost-version 'which the exhibit no longer holds \(CAS-074\)' \
  'd = rj(RE); d["exhibits"][1]["renditions"][0]["ofVersion"] = 2; wj(RE, d)'
case_fails redaction-basis-not-allowed 'on the basis privileged, which its case type does not allow \(CAS-074\)' \
  'd = rj(RE); d["exhibits"][1]["renditions"][0]["redactions"][0]["basis"] = "privileged"; wj(RE, d)'
case_fails whole-exhibit-to-third-party 'went whole to the third-party, although a redacted rendition exists \(CAS-074\)' \
  'd = rj(RE); del d["exhibits"][1]["disclosures"][0]["renditionId"]; wj(RE, d)'
case_fails machine-output-without-provenance 'is machine output without the system and the version that produced it \(CAS-071\)' \
  'd = rj(LC); del d["exhibits"][1]["provenance"]["systemVersion"]; wj(LC, d)'
case_fails working-note-as-exhibit 'is a working note that nobody promoted \(CAS-077\)' \
  'd = rj(LC); d["caseTypes"][0]["exhibitKinds"].append("working-note"); d["exhibits"][2]["kind"] = "working-note"; wj(LC, d)'
case_fails attachment-copy-not-reference 'does not hold the digest of the attachment that it stands for \(CAS-072\)' \
  'd = rj(AC); d["exhibits"][0]["applicationAttachment"]["digest"]["value"] = "0" * 64; wj(AC, d)'

# Review focus 4: a case that disappears.
case_fails open-case-without-owner 'is open and has no owner \(CAS-037\)' \
  'd = rj(AC); del d["cases"][0]["owner"]; wj(AC, d)'
case_fails stalled-case-not-flagged 'has no open task and no running or suspended clock, and no stalled flag \(CAS-038\)' \
  'd = rj(SC); del d["cases"][0]["flags"]; wj(SC, d)'
case_fails stalled-flag-not-cleared 'keeps a stalled flag although a task or a clock moves it \(CAS-038\)' \
  'd = rj(SC); del d["cases"][1]["flags"][0]["clearedAt"]; wj(SC, d)'
case_fails closure-without-reason 'closed without a closure reason \(CAS-034\)' \
  'd = rj(LC); del d["cases"][0]["stateHistory"][4]["closureReason"]; wj(LC, d)'
case_fails closure-without-notice 'closed without a notice to the parties among its exhibits \(CAS-034\)' \
  'd = rj(LC); del d["cases"][0]["stateHistory"][4]["noticeExhibitId"]; wj(LC, d)'
case_fails reopened-case-loses-closure 'closed 1 times, but keeps 0 closures \(CAS-034, CAS-035\)' \
  'd = rj(BR); del d["cases"][0]["closures"]; wj(BR, d)'
case_fails reopening-without-reason 'reopened at 2026-12-01T14:00:00Z without keeping the closure that it ended' \
  'd = rj(BR); del d["cases"][0]["closures"][0]["reopenReason"]; wj(BR, d)'
case_fails merged-case-not-closed-as-merged 'merges a case that did not close for the reason merged into that case \(CAS-103\)' \
  'd = rj(SC); l = {"id": "019d2a08-0a00-7000-8000-000000000001", "fromCaseId": d["cases"][0]["id"], "toCaseId": d["cases"][1]["id"], "kind": "merged-into", "createdAt": "2026-12-01T14:00:00Z", "createdBy": d["cases"][1]["ownerHistory"][1]["actor"], "updatedAt": "2026-12-01T14:00:00Z"}; d["caseLinks"] = [l]; wj(SC, d)'
case_fails duplicate-merged-by-the-service 'a duplicate is flagged, never merged on its own \(CAS-104\)' \
  'd = rj(SC); c = d["cases"][0]; a = {"actorId": "svc-case", "role": "service", "subjectPartyId": c["subjectPartyIds"][0], "assurance": "verified"}
c["stateHistory"].append({"state": "closed", "at": "2026-12-01T14:00:00Z", "actor": a, "reason": "duplicate", "closureReason": "merged"}); c["state"] = "closed"; del c["owner"]; del c["flags"]
c["closures"] = [{"at": "2026-12-01T14:00:00Z", "reason": "merged", "mergedIntoCaseId": d["cases"][1]["id"]}]; c["retention"]["closedAt"] = "2026-12-01T14:00:00Z"
d["caseLinks"] = [{"id": "019d2a08-0a00-7000-8000-000000000002", "fromCaseId": c["id"], "toCaseId": d["cases"][1]["id"], "kind": "merged-into", "createdAt": "2026-12-01T14:00:00Z", "createdBy": a, "updatedAt": "2026-12-01T14:00:00Z"}]; wj(SC, d)'
case_fails disposal-under-open-hold 'was disposed of under the open hold access-request-2026-0193 \(CAS-115, CAS-116\)' \
  'd = rj(RE); r = d["cases"][0]["retention"]; r["disposedAt"] = "2026-12-02T05:00:00Z"; r["tombstoneAt"] = "2026-12-02T05:00:00Z"; wj(RE, d)'
case_fails disposal-without-tombstone 'was disposed of without a tombstone \(CAS-116\)' \
  'd = rj(RE); d["holds"][0]["releasedAt"] = "2026-11-30T14:00:00Z"; d["holds"][0]["releasedBy"] = d["holds"][0]["placedBy"]; d["cases"][0]["retention"]["disposedAt"] = "2026-12-02T05:00:00Z"; wj(RE, d)'
case_fails task-on-a-closed-case 'started while the case was closed \(CAS-034\)' \
  'd = rj(LC); t = copy.deepcopy(d["tasks"][0]); t["id"] = "019d2a01-0800-7000-8000-0000000000aa"; t["createdAt"] = "2026-12-05T15:00:00Z"; d["tasks"].append(t); wj(LC, d)'
case_fails review-reopens-its-source 'reopened the case that it reviews, instead of handling the review in its own case \(CAS-101\)' \
  'd = rj(RC); s = d["cases"][0]; s["stateHistory"].append(dict(s["stateHistory"][1], at="2026-11-20T15:00:00Z", reason="revision")); wj(RC, d)'
case_fails case-type-version-changed 'names the case type permis-exemple 2.2.0, which the file does not hold \(CAS-023\)' \
  'd = rj(AC); d["cases"][0]["caseTypeVersion"] = "2.2.0"; wj(AC, d)'
case_fails reference-replaces-file-reference 'replaces the reference of its application with its own \(CAS-036\)' \
  'd = rj(AC); c = d["cases"][0]; c["reference"] = c["applicationReference"]; wj(AC, d)'

# Review focus 5: leaks.
case_fails access-event-misstates-role 'says that the reader holds no role on the case, which the participants contradict \(CAS-111\)' \
  'd = rj(LC); d["accessEvents"][0]["holdsRoleOnCase"] = False; wj(LC, d)'
case_fails projection-shows-staff-name 'staffName is not a slot of CaseStatusProjection' \
  'd = rj(LC); d["statusProjections"][0]["staffName"] = "Example Name"; wj(LC, d)'
case_fails projection-shows-outcome 'outcome is not a slot of CaseStatusProjection' \
  'd = rj(LC); d["statusProjections"][0]["outcome"] = "cancelled"; wj(LC, d)'
case_fails projection-wrong-label 'shows the label decision-made for a case in the state closed; the label is closed \(CAS-041\)' \
  'd = rj(LC); d["statusProjections"][0]["label"] = "decision-made"; wj(LC, d)'
case_fails private-hearing-without-order 'is private without an in camera order, though its policy makes hearings public \(CAS-093\)' \
  'd = rj(TH); del d["hearings"][0]["publicityOrderId"]; wj(TH, d)'
case_fails public-hearing-where-profile-says-private 'is public without a decision, though its policy makes hearings private \(CAS-093\)' \
  'p = ry(QC); p["hearingPolicies"][0]["publicityDefault"] = "private"; wy(QC, p)
d = rj(TH); h = d["hearings"][0]; h["publicity"] = "public"; del h["publicityOrderId"]; wj(TH, d)'
case_fails order-not-stated-in-decision 'is not stated in the decision, though the hearing policy asks for it \(CAS-094\)' \
  'd = rj(TH); del d["confidentialityOrders"][0]["statedInDecisionRecordId"]; wj(TH, d)'
case_fails event-holds-reference 'holds a reference number: events hold no personal value \(CAS-121\)' \
  'p = "examples/license-cancellation/events/decision-linked.json"; e = rj(p); e["data"]["resultKind"] = "7KQ2-M9PX-X"; wj(p, e)'
case_fails event-without-schema 'has no schema in registry/events/' \
  'p = "examples/license-cancellation/events/decision-linked.json"; e = rj(p); e["type"] = "org.fpsot.case.decision.outcome-known"; wj(p, e)'
case_fails telephone-despite-accommodation 'granted written contact only, yet the exhibit P-2 went to the person by telephone \(CAS-057\)' \
  'd = rj(AC); d["exhibits"][1]["disclosures"][0]["channel"] = "telephone"; wj(AC, d)'

# Review focus 6: a legal point or a jurisdiction value in the core.
case_fails calendar-in-core 'the core profile holds calendars, a value of a law \(CAS-012, CAS-014\)' \
  'p = ry(CORE); q = ry(QC); p["calendars"] = q["calendars"]; wy(CORE, p)'
case_fails deemed-decision-in-core 'the core profile gives the expiry effect deemed-acceptance, a value of a law' \
  'p = ry(CORE); p["expiryEffects"][0]["effect"] = "deemed-acceptance"; wy(CORE, p)'
case_fails publicity-default-in-core 'the core profile holds hearingPolicies, a value of a law' \
  'p = ry(CORE); q = ry(QC); p["hearingPolicies"] = q["hearingPolicies"]; wy(CORE, p)'
case_fails comparison-profile-as-normative 'a comparison profile serves a fixture only, and never sits in profiles/ \(CAS-010\)' \
  'import shutil; shutil.copy("examples/french-silence-clock/comparison-profile.yaml", "profiles/fr.yaml")'
case_fails calendar-copied-not-pinned 'is not a reference pinned to a commit of the applications profile \(CAS-012\)' \
  'p = ry(QC); p["calendars"][0]["url"] = "https://raw.githubusercontent.com/fpsot-org/fpsot-spec-applications/main/profiles/ca-qc.yaml"; wy(QC, p)'
case_fails profile-rule-without-source 'cites charter-of-rights, which is not a source of the profile \(CAS-011\)' \
  'p = ry(CF); p["regimes"][0]["sourceIds"] = ["charter-of-rights"]; wy(CF, p)'
case_fails read-source-without-date 'is read, so it states the date of the text in force \(CAS-010\)' \
  'p = ry(QC); del p["sources"][0]["date"]; wy(QC, p)'
case_fails case-type-without-core 'does not follow the core profile \(CAS-014\)' \
  'd = rj(AC); d["caseTypes"][0]["profiles"] = d["caseTypes"][0]["profiles"][1:]; wj(AC, d)'
case_fails regime-not-in-profile 'which no profile of it holds \(CAS-022\)' \
  'd = rj(AC); d["caseTypes"][0]["regimeRule"] = "general-administrative-procedure"; wj(AC, d)'
case_fails paid-representative-not-allowed 'acts for pay as officer-of-body, which the rule bar-act-tribunal of the profile does not allow \(CAS-052\)' \
  'd = rj(TH); d["participants"][3]["representation"]["paid"] = True; wj(TH, d)'
case_fails designated-representative-without-rule 'needs a designated representative under no rule of its profiles \(CAS-053\)' \
  'd = rj(TH); d["participants"][0]["needsDesignatedRepresentative"] = "minor"; wj(TH, d)'
case_fails designated-representative-missing 'had no designated representative at' \
  'd = rj(TH); d["caseTypes"][0]["profiles"].append({"code": "ca-federal", "version": "0.1.0"}); d["caseTypes"][0]["designatedRepresentativeRule"] = "irpa-designated-representative"
d["participants"][0]["needsDesignatedRepresentative"] = "minor"; wj(TH, d)'

# Hearings, tasks, batches and schemes.
case_fails session-without-booking 'with no booking of the appointments specification \(CAS-091\)' \
  'd = rj(TH); del d["hearings"][0]["sessions"][1]["bookingId"]; wj(TH, d)'
case_fails held-without-recording 'was held without the recording that its policy asks for \(CAS-098\)' \
  'd = rj(TH); del d["hearings"][0]["recordingExhibitIds"]; wj(TH, d)'
case_fails held-without-attendance 'without its attendance \(CAS-096\)' \
  'd = rj(TH); del d["hearings"][0]["sessions"][1]["attendance"]; wj(TH, d)'
case_fails interpretation-without-interpreter 'provided interpretation without an interpreter on record \(CAS-095\)' \
  'd = rj(TH); del d["hearings"][0]["interpretation"][0]["interpreterParticipantId"]; wj(TH, d)'
case_fails batch-review-group-task 'does not open exactly one review task on each case that it found \(CAS-105, CAS-106\)' \
  'd = rj(BR); d["tasks"][1]["caseId"] = d["tasks"][0]["caseId"]; wj(BR, d)'
case_fails completed-task-without-outcome 'was completed without an outcome code \(CAS-080\)' \
  'd = rj(LC); del d["tasks"][0]["outcome"]; wj(LC, d)'
case_fails application-status-not-fed 'shows an expected date that the clock of the case does not give \(CAS-040\)' \
  'd = rj(AC); d["applicationStatus"][0]["expectedDecisionDate"] = "2026-12-04"; wj(AC, d)'
case_fails scheme-and-enum-differ 'does not hold the codes of the scheme \(VOC-060, VOC-062\)' \
  'p = "vocabularies/case-closure-reasons.jsonld"; v = rj(p); v["@graph"] = v["@graph"][:-1]; wj(p, v)'
case_fails weak-digest 'names a weak digest' \
  'd = rj(LC); d["exhibits"][0]["versions"][0]["digest"]["algorithm"] = "sha1"; wj(LC, d)'
case_fails real-domain-in-example 'which is not a domain reserved for documentation \(CAS-125\)' \
  'd = rj(LC); d["exhibits"][0]["versions"][0]["documentUri"] = "https://documents.canada.ca/x"; wj(LC, d)'

# Accepted changes: the check does not refuse what the rules allow.
case_passes extension-with-its-deadline \
  'd = rj(TH); k = d["cases"][0]["clocks"][0]; x = {"id": "019d2a03-0660-7000-8000-000000000002", "legalSource": {"uri": "https://www.legisquebec.gouv.qc.ca/fr/document/lc/J-3#se:146"}, "reason": "complex-matter", "decidedBy": d["cases"][0]["stateHistory"][2]["actor"], "decidedAt": "2026-11-20T15:00:00Z", "previousDate": "2027-02-12", "newDate": "2027-03-12"}
k["extensions"] = [x]; k["deadlineHistory"] = [k["deadline"]]; k["deadline"] = dict(k["deadline"], date="2027-03-12", recordedAt="2026-11-20T15:00:00Z", extensionId=x["id"]); wj(TH, d)'
case_passes recusal-request-dismissed \
  'd = rj(TH); a = d["cases"][0]["stateHistory"][1]["actor"]
d["recusals"].append({"id": "019d2a03-0540-7000-8000-000000000002", "caseId": d["cases"][0]["id"], "actorId": "membre-0158", "kind": "requested", "ground": "apprehension-of-bias", "at": "2026-10-20T13:00:00Z", "requestedByParticipantId": d["participants"][1]["id"], "outcome": "dismissed", "decidedAt": "2026-10-22T13:00:00Z", "decidedBy": a, "createdAt": "2026-10-20T13:00:00Z", "updatedAt": "2026-10-22T13:00:00Z"}); wj(TH, d)'
case_passes redacted-exhibit-to-the-complainant \
  'd = rj(RE); e = d["exhibits"][1]; e["disclosures"].append({"participantId": d["participants"][0]["id"], "at": "2026-11-18T15:00:00Z", "channel": "email", "renditionId": e["renditions"][0]["id"], "by": e["disclosures"][0]["by"]}); wj(RE, d)'
case_passes notice-of-intent-waived \
  'd = rj(LC); d["noticesOfIntent"][0]["waivedAt"] = "2026-11-20T18:30:00Z"; d["cases"][0]["decisionLinks"][0]["linkedAt"] = "2026-11-25T15:00:00Z"; wj(LC, d)'

[ $fail -eq 0 ] && echo "PASS: every case"
exit $fail
