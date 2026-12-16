# SPDX-License-Identifier: Apache-2.0
"""Checks the example files of the FPSOT case specification.

Usage: python3 -I examples/check-examples.py [ROOT]

ROOT is the repository root, by default the parent of this folder. The check reads
model/case.yaml with its imports, profiles/, vocabularies/, registry/events/ and examples/. It needs
the Python standard library, PyYAML and tzdata (examples/requirements.txt).

It runs three kinds of checks, and reports every failure with the rule it breaks.

- Schema checks: each file against its class of the LinkML model, through a small reader of the
  parts of LinkML that the model uses (class attributes, required slots, ranges, types, patterns,
  enumerations, lists and closed classes). It is not a LinkML validator; examples/test-examples.sh
  also runs linkml-validate when it is installed. Events are checked against the JSON Schemas of
  their types, with a small reader of the keywords that they use. The concept schemes in
  vocabularies/ must hold the same codes as the enumerations of the model.
- Integrity: no file names MD5 or SHA-1; links and telephone numbers in the examples are synthetic.
- Structural checks of the rules: the core profile holds no value of a law, and every other
  profile cites its sources and points to its calendars by a pinned reference; case types take
  every legal value from their profiles; cases move only along the moves of CAS-032, reach decided
  only through a decision record, close with a coded reason and a notice, keep each closure when
  they reopen, have one owner while open, carry a stalled flag when nothing moves them (no task
  and no clock, no act for the time of the case type, every task overdue, or a suspension past the
  time to respond of its cause), keep their retention data as references, and reference the clocks
  of their application file without copying them; clocks start, stop, suspend and resume only with
  a record, never run during a suspension, end each suspension by a resume or by a stop with its
  cause, take their deadlines from a calendar of a profile or from a person after a referral, take
  only the extensions that their profile allows, and never decide on expiry, nor let the service
  link a deemed decision; a link marked deemed follows the expiry of its clock and is decided;
  adversity follows from the result kind and the full-grant outcomes of the decision type; an
  adverse decision follows a notice of intent when the regime asks for one,
  and relies only on exhibits that each party saw, in time to answer them where the regime gives
  that chance; exhibits keep their versions and their originals, reach only the roles that their
  class reaches, record their provenance and the system that produced them, and are never working
  notes; a recused actor never acts again on the case, and a review never goes to, nor lets act, a
  person who took part in the decision under review; requests for information in a case that no
  application opened are tasks with their exhibits and a due clock; hearings take their publicity,
  formats, recording and statement of orders from a policy of the profile, and record attendance
  and adjournments; links never reopen the case that they challenge; a batch review opens one task
  per case found, in a new linked review case when a decision record decided it; a hold blocks
  disposal; an access event says whether the reader holds a role on the case; projections map each
  state to one label; events name their actor and hold no personal value; each concept scheme has
  its Turtle and CSV files and says whether a minor release can add concepts; the English and
  French features match.
"""
import glob
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import yaml

BUILTIN = {"string", "integer", "boolean", "uri", "date", "datetime", "double", "float"}
URI = re.compile(r"^(https?://|mailto:|tel:)\S+$")
CROCKFORD = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
CHECK_SYMBOLS = CROCKFORD + "*~$=U"
WEAK_DIGEST = re.compile(r"(?i)(md5|sha-?1)(?![0-9])")
SYNTHETIC_HOST = re.compile(r"(^|\.)(example\.(org|com|net)|[a-z0-9-]+\.example)$")
# Hosts of the texts of law that case types cite as legal sources (DEC-031).
LAW_HOST = re.compile(r"^(laws-lois\.justice\.gc\.ca|gazette\.gc\.ca|www\.legisquebec\.gouv\.qc\.ca|www\.legifrance\.gouv\.fr)$")
PINNED = re.compile(r"^https://raw\.githubusercontent\.com/[^/]+/[^/]+/[0-9a-f]{40}/")

# Moves between core states (CAS-032). None is the opening of a case.
MOVES = {None: {"open"},
         "open": {"in-progress", "suspended", "awaiting-decision", "closed"},
         "in-progress": {"suspended", "awaiting-decision", "closed"},
         "suspended": {"in-progress", "closed"},
         "awaiting-decision": {"decided", "in-progress", "closed"},
         "decided": {"closed"},
         "closed": {"in-progress"}}
STAFF_ROLES = {"handler", "recommending-officer", "decision-maker", "reviewer", "adviser", "member"}
AFFECTED_ROLES = {"applicant", "respondent", "interested-party"}
# Who the classes of REG-070 reach (CAS-073): parties and those who act for them, and staff.
PARTY_SIDE_ROLES = AFFECTED_ROLES | {"intervener", "representative", "designated-representative"}
DEEMED_EFFECTS = {"deemed-acceptance", "deemed-rejection"}
REVIEW_LINKS = {"review-of", "reconsideration-of", "appeal-of", "revision-of", "judicial-review-of"}
INDEPENDENCE_LINKS = {"review-of", "reconsideration-of", "revision-of"}
WITHHOLDING_ORDERS = {"non-disclosure", "restricted-record", "sealed-exhibit"}
# Labels of a status projection (CAS-041) and of the projection of an application (APP-080).
CASE_LABELS = {"open": "received", "in-progress": "in-progress", "suspended": "on-hold",
               "awaiting-decision": "in-progress", "decided": "decision-made", "closed": "closed"}
APP_LABELS = {"open": "in-progress", "in-progress": "in-progress", "suspended": "in-progress",
              "awaiting-decision": "in-progress", "decided": "decision-made", "closed": "decision-made"}
REG_070 = ["public", "parties", "agency", "restricted"]

failures = []


def fail(where, message, rule):
    failures.append(f"FAIL: {where}: {message} ({rule})")


def load(path):
    with open(path, encoding="utf-8") as f:
        if path.endswith((".yaml", ".yml")):
            return yaml.safe_load(f)
        return json.load(f)


def instant(s):
    return datetime.strptime(s[:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)


def day(s):
    return date.fromisoformat(s)


def add_duration(at, iso):
    """Adds an ISO 8601 duration of years, months, weeks and days (DAT-020) to an instant."""
    m = re.fullmatch(r"P(?:(\d+)Y)?(?:(\d+)M)?(?:(\d+)W)?(?:(\d+)D)?", iso or "")
    if not m or not any(m.groups()):
        return None
    y, mo, w, d = (int(g or 0) for g in m.groups())
    months = at.month - 1 + mo + 12 * y
    year, month = at.year + months // 12, months % 12 + 1
    last = [31, 29 if year % 4 == 0 and (year % 100 or year % 400 == 0) else 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1]
    return at.replace(year=year, month=month, day=min(at.day, last)) + timedelta(days=d + 7 * w)


def reference_ok(ref):
    m = re.fullmatch(r"([0-9A-HJKMNP-TV-Z]{4})-([0-9A-HJKMNP-TV-Z]{4})-(.)", ref or "")
    if not m:
        return False
    v = 0
    for ch in m.group(1) + m.group(2):
        v = v * 32 + CROCKFORD.index(ch)
    return CHECK_SYMBOLS[v % 37] == m.group(3)


class Model:
    """The parts of a LinkML schema that the check reads."""

    def __init__(self, path):
        self.types, self.classes, self.enums = {}, {}, {}
        self.seen = set()
        self._read(path)

    def _read(self, path):
        path = os.path.normpath(path)
        if path in self.seen:
            return
        self.seen.add(path)
        schema = load(path)
        for imp in schema.get("imports") or []:
            if not imp.startswith("linkml:"):
                # LinkML resolves an import against the folder of the schema that imports it.
                self._read(os.path.join(os.path.dirname(path), imp + ".yaml"))
        for key, store in (("types", self.types), ("classes", self.classes), ("enums", self.enums)):
            for name, spec in (schema.get(key) or {}).items():
                if name in store:
                    old, new = dict(store[name] or {}), dict(spec or {})
                    old.pop("description", None)
                    new.pop("description", None)
                    if old != new:
                        fail(path, f"{name} is defined twice, in this schema and in an import", "CAS-004")
                store.setdefault(name, spec)

    def attrs(self, cls):
        chain, c = [], cls
        while c:
            chain.append(c)
            c = self.classes[c].get("is_a")
        merged = {}
        for c in reversed(chain):
            for name, slot in (self.classes[c].get("attributes") or {}).items():
                merged[name] = dict(slot or {})
            for name, usage in (self.classes[c].get("slot_usage") or {}).items():
                merged.setdefault(name, {}).update(usage or {})
        return merged

    def identifier(self, cls):
        for slot in self.attrs(cls).values():
            if slot.get("identifier"):
                return slot
        return None

    def base(self, rng):
        patterns = []
        while rng not in BUILTIN:
            t = self.types[rng]
            if t.get("pattern"):
                patterns.append(t["pattern"])
            rng = t["typeof"]
        return rng, patterns

    def check(self, obj, cls, where, rule, path="$"):
        spec = self.classes[cls]
        if spec.get("class_uri") == "linkml:Any":
            return
        if not isinstance(obj, dict):
            fail(where, f"{path} must be an object of class {cls}", rule)
            return
        attrs = self.attrs(cls)
        for key in obj:
            if key not in attrs and not spec.get("extra_slots"):
                fail(where, f"{path}.{key} is not a slot of {cls}", rule)
        for name, slot in attrs.items():
            if name not in obj:
                if slot.get("required") or slot.get("identifier"):
                    fail(where, f"{path}.{name} is required in {cls}", rule)
                continue
            value = obj[name]
            if slot.get("multivalued"):
                if not isinstance(value, list) or not value:
                    fail(where, f"{path}.{name} must be a list with at least one item", rule)
                    continue
                for i, item in enumerate(value):
                    self.value(item, slot, where, rule, f"{path}.{name}[{i}]")
            else:
                self.value(value, slot, where, rule, f"{path}.{name}")

    def value(self, v, slot, where, rule, path):
        rng = slot.get("range", "string")
        if rng in self.enums:
            if v not in (self.enums[rng].get("permissible_values") or {}):
                fail(where, f"{path} has {v!r}, which is not a value of {rng}", rule)
            return
        if rng in self.classes:
            ident = self.identifier(rng)
            if slot.get("inlined") or slot.get("inlined_as_list") or ident is None:
                self.check(v, rng, where, rule, path)
            else:
                self.value(v, ident, where, rule, path)
            return
        base, patterns = self.base(rng)
        if slot.get("pattern"):
            patterns.append(slot["pattern"])
        ok = {"integer": isinstance(v, int) and not isinstance(v, bool),
              "boolean": isinstance(v, bool),
              "double": isinstance(v, (int, float)) and not isinstance(v, bool),
              "uri": isinstance(v, str) and bool(URI.match(v))}.get(base, isinstance(v, str))
        if not ok:
            fail(where, f"{path} has {v!r}, which is not a {rng}", rule)
            return
        for p in patterns:
            if isinstance(v, str) and not re.search(p, v):
                fail(where, f"{path} has {v!r}, which does not match the pattern of {rng}", rule)
        for key, cmp in (("minimum_value", lambda a, b: a < b), ("maximum_value", lambda a, b: a > b)):
            limit = slot.get(key, (self.types.get(rng) or {}).get(key))
            if limit is not None and cmp(v, limit):
                fail(where, f"{path} is out of the range of {rng}", rule)


def json_schema_check(value, schema, where, path, rule):
    """The keywords that the event schemas use."""
    t = schema.get("type")
    kinds = {"object": dict, "string": str, "array": list, "boolean": bool}
    if t in kinds and not isinstance(value, kinds[t]):
        fail(where, f"{path} must be of type {t}", rule)
        return
    if "enum" in schema and value not in schema["enum"]:
        fail(where, f"{path} has {value!r}, which the schema does not allow", rule)
    if "pattern" in schema and isinstance(value, str) and not re.search(schema["pattern"], value):
        fail(where, f"{path} does not match the pattern of the schema", rule)
    if t == "object":
        for k in schema.get("required") or []:
            if k not in value:
                fail(where, f"{path}.{k} is required by the schema", rule)
        for k, v in value.items():
            if k in (schema.get("properties") or {}):
                json_schema_check(v, schema["properties"][k], where, f"{path}.{k}", rule)
            elif schema.get("additionalProperties") is False:
                fail(where, f"{path}.{k} is not allowed by the schema", rule)


# ---------------------------------------------------------------------------------------------
# Profiles and concept schemes


def check_profile(model, p, where, in_examples):
    model.check(p, "CaseProfile", where, "CAS-010")
    code = p.get("code")
    ids = {s.get("id") for s in p.get("sources") or []}
    if code == "core":
        # The core profile holds no value of a law (CAS-012, CAS-014).
        for key in ("sources", "jurisdiction", "calendars", "regimes", "extensionRules", "representationRules",
                    "designatedRepresentativeRules", "hearingPolicies", "redactionBases", "orderGrounds", "rules"):
            if p.get(key):
                fail(where, f"the core profile holds {key}, a value of a law", "CAS-012, CAS-014")
        for r in p.get("expiryEffects") or []:
            if r.get("effect") != "none" or r.get("sourceIds"):
                fail(where, f"the core profile gives the expiry effect {r.get('effect')}, a value of a law", "CAS-012, CAS-065")
        d = p.get("defaults") or {}
        if not d:
            fail(where, "the core profile sets the defaults", "CAS-014")
        elif d.get("expiryEffect") != "none" or d.get("duplicateAction") != "warn" or d.get("workingNotesAreExhibits") is not False:
            fail(where, "the defaults are no expiry effect, a warning on duplicates and working notes that are not exhibits", "CAS-014")
        if [x.get("code") for x in sorted(p.get("confidentialityLevels") or [], key=lambda x: x.get("rank", 0))] != REG_070:
            fail(where, "the core confidentiality scheme is the four visibility classes of REG-070", "CAS-113")
        return
    if p.get("defaults"):
        fail(where, "only the core profile sets defaults", "CAS-014")
    if not p.get("jurisdiction"):
        fail(where, "a jurisdiction profile names its jurisdiction", "CAS-010")
    if p.get("comparisonOnly") and not in_examples:
        fail(where, "a comparison profile serves a fixture only, and never sits in profiles/", "CAS-010")
    if not ids:
        fail(where, "a jurisdiction profile lists its sources", "CAS-010")
    for s in p.get("sources") or []:
        if s.get("verification") == "read" and not s.get("date"):
            fail(where, f"source {s.get('id')} is read, so it states the date of the text in force", "CAS-010")

    def cites(sids, what):
        if not sids:
            fail(where, f"{what} cites no source", "CAS-011")
        for sid in sids or []:
            if sid not in ids:
                fail(where, f"{what} cites {sid}, which is not a source of the profile", "CAS-011")

    for c in p.get("calendars") or []:
        if not PINNED.match(c.get("url", "")):
            fail(where, f"calendar {c.get('code')} is not a reference pinned to a commit of the applications profile", "CAS-012")
    for key in ("regimes", "expiryEffects", "extensionRules", "representationRules", "designatedRepresentativeRules",
                "hearingPolicies"):
        for r in p.get(key) or []:
            cites(r.get("sourceIds"), f"{key} {r.get('code')}")
    for r in p.get("redactionBases") or []:
        cites(r.get("sourceIds"), f"redaction basis {r.get('basis')}")
    for r in p.get("rules") or []:
        cites(r.get("sourceIds"), f"rule {r.get('code')}")
    for r in p.get("orderGrounds") or []:
        cites([r.get("sourceId")], f"order ground {r.get('code')}")
    for r in p.get("confidentialityLevels") or []:
        cites([r.get("sourceId")], f"confidentiality level {r.get('code')}")


def check_profiles(model, root):
    profiles = {}
    for path in sorted(glob.glob(os.path.join(root, "profiles", "*.yaml"))):
        p = load(path)
        check_profile(model, p, os.path.relpath(path, root), False)
        profiles[p.get("code")] = p
    if "core" not in profiles:
        fail("profiles", "the core profile is missing", "CAS-014")
    for path in sorted(glob.glob(os.path.join(root, "examples", "*", "comparison-profile.yaml"))):
        p = load(path)
        where = os.path.relpath(path, root)
        if not p.get("comparisonOnly"):
            fail(where, "a profile in an example folder is a comparison profile", "CAS-010")
        check_profile(model, p, where, True)
        profiles[p.get("code")] = p
    return profiles


def check_vocabularies(model, root):
    for path in sorted(glob.glob(os.path.join(root, "vocabularies", "*.jsonld"))):
        where = os.path.relpath(path, root)
        # Each release is Turtle, its source, and JSON-LD and CSV generated from it (VOC-050 to VOC-052).
        for ext in (".ttl", ".csv"):
            if not os.path.exists(path[:-len(".jsonld")] + ext):
                fail(where, f"has no {ext} file of the same release", "VOC-050, VOC-052")
        graph = load(path).get("@graph") or []
        scheme = [g for g in graph if g.get("@type") == "skos:ConceptScheme"]
        if len(scheme) != 1:
            fail(where, "holds one concept scheme", "VOC-001")
            continue
        notes = scheme[0].get("skos:scopeNote") or []
        notes = notes if isinstance(notes, list) else [notes]
        if sorted(n.get("@language") for n in notes if "minor" in n.get("@value", "") or "mineure" in n.get("@value", "")) != ["en", "fr"]:
            fail(where, "does not say whether a minor release can add concepts", "VOC-037")
        sid = scheme[0]["@id"]
        codes = []
        for g in graph:
            if g.get("@type") != "skos:Concept":
                continue
            code = g.get("skos:notation")
            codes.append(code)
            if g.get("@id") != f"{sid}/concepts/{code}":
                fail(where, f"concept {code} has the URI {g.get('@id')}", "VOC-003")
            langs = sorted(x.get("@language") for x in g.get("skos:prefLabel") or [])
            if langs != ["en", "fr"]:
                fail(where, f"concept {code} has no label in English and in French", "VOC-010")
        enums = [n for n, e in model.enums.items() if sid in (e.get("see_also") or [])]
        if len(enums) != 1:
            fail(where, "no enumeration of the model names this scheme in see_also", "VOC-061")
            continue
        values = list((model.enums[enums[0]].get("permissible_values") or {}).keys())
        if sorted(values) != sorted(codes):
            fail(where, f"the enumeration {enums[0]} does not hold the codes of the scheme", "VOC-060, VOC-062")


# ---------------------------------------------------------------------------------------------
# One example file


class Ctx:
    def __init__(self, where, doc, profiles):
        self.where, self.doc, self.profiles = where, doc, profiles
        self.types = {(t.get("code"), t.get("version")): t for t in doc.get("caseTypes") or []}
        self.cases = {c["id"]: c for c in doc.get("cases") or []}
        self.parts = {p["id"]: p for p in doc.get("participants") or []}
        self.exhibits = {e["id"]: e for e in doc.get("exhibits") or []}
        self.notes = {n["id"]: n for n in doc.get("notes") or []}
        self.tasks = {t["id"]: t for t in doc.get("tasks") or []}
        self.orders = {o["id"]: o for o in doc.get("confidentialityOrders") or []}
        self.hearings = {h["id"]: h for h in doc.get("hearings") or []}
        self.links = {k["id"]: k for k in doc.get("caseLinks") or []}
        self.holds = doc.get("holds") or []

    def ctype(self, case):
        return self.types.get((case.get("caseType"), case.get("caseTypeVersion")))

    def profile_items(self, ctype, key):
        out = []
        for ref in (ctype or {}).get("profiles") or []:
            p = self.profiles.get(ref.get("code"))
            if p is None or p.get("version") != ref.get("version"):
                fail(self.where, f"case type {ctype.get('code')} names the profile {ref.get('code')} {ref.get('version')}, which does not exist", "CAS-010, CAS-020")
                continue
            out += p.get(key) or []
        return out

    def item(self, ctype, key, code, field="code"):
        for x in self.profile_items(ctype, key):
            if x.get(field) == code:
                return x
        return None

    def scheme(self, ctype):
        own = [p for r in ctype.get("profiles") or [] for p in [self.profiles.get(r.get("code"))]
               if p and p.get("code") != "core" and p.get("confidentialityLevels")]
        src = own[0] if own else self.profiles.get("core") or {}
        return {x.get("code") for x in src.get("confidentialityLevels") or []}

    def case_parts(self, case_id):
        return [p for p in self.parts.values() if p.get("caseId") == case_id]


def valid_at(p, at):
    v = p.get("validity") or {}
    return v.get("start", "") <= at and (not v.get("end") or at < v["end"])


def check_case_types(c):
    for (code, version), t in c.types.items():
        w = f"{c.where}: case type {code} {version}"
        if "core" not in [r.get("code") for r in t.get("profiles") or []]:
            fail(w, "does not follow the core profile", "CAS-014")
        reg = c.item(t, "regimes", t.get("regimeRule"))
        if reg is None:
            fail(w, f"names the regime rule {t.get('regimeRule')}, which no profile of it holds", "CAS-022")
        elif reg.get("regime") != t.get("regime"):
            fail(w, f"declares the regime {t.get('regime')}, but its rule sets {reg.get('regime')}", "CAS-022")
        for m in t.get("moves") or []:
            if m.get("to") not in MOVES.get(m.get("from"), set()):
                fail(w, f"allows the move {m.get('from')} to {m.get('to')}, which CAS-032 does not list", "CAS-021, CAS-032")
        for k in t.get("clocks") or []:
            kw = f"{w}: clock {k.get('code')}"
            if not k.get("periodDays") and not k.get("period"):
                fail(kw, "gives no period", "CAS-060")
            if k.get("kind") == "statutory" and not k.get("legalSource"):
                fail(kw, "is statutory and cites no legal source", "CAS-060, DEC-031")
            if k.get("owedBy") == "participant" and k.get("owedByRole") not in (t.get("roles") or []):
                fail(kw, "is owed by a participant without a role of the case type", "CAS-060")
            if k.get("calendar") and c.item(t, "calendars", k["calendar"]) is None:
                fail(kw, f"names the calendar {k['calendar']}, which no profile of it holds", "CAS-061")
            rule = c.item(t, "expiryEffects", k.get("expiryEffectRule"))
            if rule is None:
                fail(kw, f"names the expiry effect rule {k.get('expiryEffectRule')}, which no profile of it holds", "CAS-065")
            elif rule.get("effect") in DEEMED_EFFECTS and k.get("deemedDecisionType") not in [x.get("code") for x in t.get("decisionTypes") or []]:
                fail(kw, f"has the effect {rule.get('effect')} on expiry without a deemed decision type of its case type", "CAS-065")
            if k.get("extensionAllowed") and (not k.get("maxExtensionDays") or c.item(t, "extensionRules", k.get("extensionRule")) is None):
                fail(kw, "allows extension without a cap and an extension rule of its profiles", "CAS-063")
            if k.get("suspensionAllowed") and not k.get("suspensionEffect"):
                fail(kw, "allows suspension without saying whether it pauses or restarts the clock", "CAS-064")
        if t.get("hearingPolicy") and c.item(t, "hearingPolicies", t["hearingPolicy"]) is None:
            fail(w, f"names the hearing policy {t['hearingPolicy']}, which no profile of it holds", "CAS-092")
        allowed = {x.get("basis") for x in c.profile_items(t, "redactionBases")}
        for b in t.get("redactionBases") or []:
            if b not in allowed:
                fail(w, f"allows the redaction basis {b}, which no profile of it allows", "CAS-074")
        grounds = {x.get("code") for x in c.profile_items(t, "orderGrounds")}
        for g in t.get("orderGrounds") or []:
            if g not in grounds:
                fail(w, f"allows the order ground {g}, which no profile of it gives", "CAS-094")
        if t.get("representationRule") and c.item(t, "representationRules", t["representationRule"]) is None:
            fail(w, f"names the representation rule {t['representationRule']}, which no profile of it holds", "CAS-052")
        if t.get("designatedRepresentativeRule") and c.item(t, "designatedRepresentativeRules", t["designatedRepresentativeRule"]) is None:
            fail(w, f"names the rule {t['designatedRepresentativeRule']}, which no profile of it holds", "CAS-053")
        if t.get("confidentialityLevel") not in c.scheme(t):
            fail(w, f"has the confidentiality level {t.get('confidentialityLevel')}, which the scheme of its profiles does not hold", "CAS-113")
        for s in t.get("serviceStandards") or []:
            if s.get("startEvent") == s.get("stopEvent"):
                fail(w, f"service standard {s.get('code')} starts and stops on the same event", "CAS-024")


# The final states of an application file under APP-030; the case closures that need the file to move
# with them (CAS-040).
FILE_FINAL = {"decided", "withdrawn", "closed"}
FILE_MUST_MOVE = {"no-further-action", "agreement"}


def check_file_move(c, case, w):
    """A case that an application opened closes as no-further-action or agreement only when its file
    moves with it, to closed for a reason of APP-039, to decided or to withdrawn; an agreement never
    closes the file (CAS-040). The check runs where the example carries the file."""
    f = next((x for x in c.doc.get("applicationFiles") or [] if x.get("id") == case.get("applicationFileId")), None)
    if f is None:
        return
    for h in case.get("stateHistory") or []:
        reason = h.get("closureReason")
        if h.get("state") != "closed" or reason not in FILE_MUST_MOVE:
            continue
        then = [x.get("state") for x in f.get("stateHistory") or [] if x.get("at", "") <= h.get("at", "")]
        state = then[-1] if then else None
        if state not in FILE_FINAL:
            fail(w, f"closes as {reason} at {h.get('at')} while its application file stays {state}, with no move under APP-039, APP-032 or a withdrawal", "CAS-040")
        elif reason == "agreement" and state == "closed":
            fail(w, "closes as agreement, and its application file is closed: an agreement ends the file by a decision or a withdrawal", "CAS-040")


def check_cases(c):
    for case in c.cases.values():
        w = f"{c.where}: case {case.get('reference')}"
        t = c.ctype(case)
        if t is None:
            fail(w, f"names the case type {case.get('caseType')} {case.get('caseTypeVersion')}, which the file does not hold", "CAS-023")
            continue
        migr = case.get("typeMigrations") or []
        if migr and migr[-1].get("toVersion") != case.get("caseTypeVersion"):
            fail(w, "keeps another case-type version than its last recorded migration", "CAS-023")
        opened_type = c.types.get((case.get("caseType"), migr[0]["fromVersion"] if migr else case.get("caseTypeVersion")))
        if opened_type and opened_type.get("status") != "active":
            fail(w, f"opened under a case type in the status {opened_type.get('status')}", "CAS-020")
        if not reference_ok(case.get("reference")):
            fail(w, "its reference does not follow APP-045 or its check character does not match", "CAS-036")
        if case.get("applicationReference") == case.get("reference"):
            fail(w, "replaces the reference of its application with its own", "CAS-036")
        if case.get("openingCause") == "application":
            if not case.get("applicationFileId") or not case.get("applicationReference"):
                fail(w, "an application opened it, but it names no file and no file reference", "CAS-040")
        elif case.get("applicationFileId"):
            fail(w, f"names an application file, but its opening cause is {case.get('openingCause')}", "CAS-040")
        if case.get("subState") and case.get("subState") not in {s.get("code") for s in t.get("subStates") or [] if s.get("under") == case.get("state")}:
            fail(w, f"is in the sub-state {case.get('subState')}, which its case type does not hold under {case.get('state')}", "CAS-031")
        if case.get("confidentialityLevel") not in c.scheme(t):
            fail(w, f"has the confidentiality level {case.get('confidentialityLevel')}, which the scheme of its profiles does not hold", "CAS-113")
        check_file_clocks(c, case, t, w)
        check_file_move(c, case, w)
        check_history(c, case, t, w)
        check_owner(c, case, w)
        check_stall(c, case, t, w)
        check_retention(c, case, w)
        check_decisions(c, case, t, w)
        for clock in case.get("clocks") or []:
            check_clock(c, case, t, clock, f"{w}: clock {clock.get('code')}")
        check_independence(c, case, t, w)


def check_file_clocks(c, case, t, w):
    """A clock that the application file holds stays on the file as the record (APP-054); the case
    references it and holds no copy. A clock that only the case has lives on the case (CAS-040)."""
    on_file = {k.get("code") for k in t.get("clocks") or [] if k.get("onApplicationFile")}
    refs = case.get("fileClocks") or []
    if not case.get("applicationFileId"):
        if refs:
            fail(w, "references clocks of an application file, but no application opened it", "CAS-040")
        return
    for f in refs:
        if f.get("fileId") != case["applicationFileId"]:
            fail(w, f"references the clock {f.get('clockCode')} of another application file", "CAS-040")
    codes = {f.get("clockCode") for f in refs}
    for code in sorted(on_file - codes):
        fail(w, f"does not reference the clock {code} of its application file", "CAS-040")
    for k in case.get("clocks") or []:
        if k.get("code") in on_file | codes:
            fail(w, f"holds a copy of the clock {k.get('code')} of its application file, which stays the record there", "CAS-040, APP-054")


def check_history(c, case, t, w):
    hist = case.get("stateHistory") or []
    prev, prev_at, decided, closes = None, "", False, []
    allowed = {(m.get("from"), m.get("to")) for m in t.get("moves") or []}
    for i, h in enumerate(hist):
        st, at = h.get("state"), h.get("at", "")
        if st not in MOVES.get(prev, set()):
            fail(w, f"moves from {prev} to {st}, which CAS-032 does not allow", "CAS-032")
        elif allowed and (prev, st) not in allowed:
            fail(w, f"moves from {prev} to {st}, which its case type does not allow", "CAS-021, CAS-032")
        if at < prev_at:
            fail(w, f"has a move at {at} before the move at {prev_at}", "CAS-032")
        if st == "decided":
            if not h.get("decisionRecordId") or h.get("resultKind") != "decided":
                fail(w, "moved to decided without a decision record of the result kind decided", "CAS-033")
            elif h["decisionRecordId"] not in [d.get("decisionRecordId") for d in case.get("decisionLinks") or []]:
                fail(w, "moved to decided on a decision record that it does not link", "CAS-033")
            decided = True
        if st == "suspended" and (not h.get("noticeExhibitId") or not h.get("suspensionIds")):
            fail(w, "moved to suspended without the suspensions it records and their notice", "CAS-062")
        if st == "closed":
            closes.append(h)
            if not h.get("closureReason"):
                fail(w, "closed without a closure reason", "CAS-034")
            elif h["closureReason"] != "entered-in-error" and h.get("noticeExhibitId") not in c.exhibits:
                fail(w, "closed without a notice to the parties among its exhibits", "CAS-034")
            if h.get("closureReason") == "decided" and not decided:
                fail(w, "closed with the reason decided, but never moved to decided", "CAS-034")
        if prev == "closed" and st == "in-progress":
            match = [x for x in case.get("closures") or [] if x.get("reopenedAt") == at]
            if not match or not match[0].get("reopenReason"):
                fail(w, f"reopened at {at} without keeping the closure that it ended, with a reason", "CAS-035")
            decided = False
        prev, prev_at = st, at
    if hist and hist[-1].get("state") != case.get("state"):
        fail(w, f"is in the state {case.get('state')}, but its last move is to {hist[-1].get('state')}", "CAS-032")
    closures = case.get("closures") or []
    if len(closures) != len(closes):
        fail(w, f"closed {len(closes)} times, but keeps {len(closures)} closures", "CAS-034, CAS-035")
    for h, k in zip(closes, closures):
        if h.get("at") != k.get("at") or h.get("closureReason") != k.get("reason"):
            fail(w, f"keeps a closure that does not match its move to closed at {h.get('at')}", "CAS-034, CAS-035")
        if k.get("reason") == "decided" and not k.get("decisionRecordId"):
            fail(w, "keeps a closure for the reason decided without its decision record", "CAS-034")
        if k.get("reason") == "merged" and not k.get("mergedIntoCaseId"):
            fail(w, "keeps a closure for the reason merged without the case that took it over", "CAS-103")
    # A closed case is read-only: no task, decision or hearing starts while it stays closed.
    spans = []
    for i, h in enumerate(hist):
        if h.get("state") == "closed":
            nxt = hist[i + 1]["at"] if i + 1 < len(hist) else "9999"
            spans.append((h.get("at", ""), nxt))
    for task in c.tasks.values():
        if task.get("caseId") == case["id"] and any(a < task.get("createdAt", "") < b for a, b in spans):
            fail(w, f"task {task.get('type')} started while the case was closed", "CAS-034")
    for d in case.get("decisionLinks") or []:
        if any(a < d.get("linkedAt", "") < b for a, b in spans):
            fail(w, "linked a decision while the case was closed", "CAS-034")


def check_owner(c, case, w):
    o = case.get("owner")
    if case.get("state") != "closed" and not o:
        fail(w, "is open and has no owner", "CAS-037")
    for x in [o] + [h.get("owner") for h in case.get("ownerHistory") or []]:
        if not x:
            continue
        if x.get("kind") == "person" and not x.get("actorId"):
            fail(w, "has a person as owner without the account of that person", "CAS-037")
        if x.get("kind") == "queue" and (not x.get("queueCode") or not x.get("unitPartyId")):
            fail(w, "has a queue as owner without the queue and its unit", "CAS-037")
    hist = case.get("ownerHistory") or []
    if o and hist and hist[-1].get("owner") != o:
        fail(w, "has an owner that its owner history does not end with", "CAS-037")
    if o and not hist:
        fail(w, "has an owner with no change of owner on record", "CAS-037")


def due_date(c, case, task):
    """The deadline of the due clock of a task, or None."""
    k = next((k for k in case.get("clocks") or [] if k.get("code") == task.get("dueClockCode")
              and k.get("scopeId", task["id"]) == task["id"]), None)
    return ((k or {}).get("deadline") or {}).get("date")


def check_stall(c, case, t, w):
    for f in case.get("flags") or []:
        if f.get("kind") == "urgent" and not f.get("reason"):
            fail(w, "is flagged urgent without a reason", "CAS-038")
    if case.get("state") == "closed":
        return
    now = c.doc.get("exportedAt") or case.get("updatedAt", "")
    today = now[:10]
    tasks = [x for x in c.tasks.values() if x.get("caseId") == case["id"]]
    open_tasks = [x for x in tasks if x.get("state") in ("open", "in-progress")]
    moving = []
    for k in case.get("clocks") or []:
        changes = (k.get("history") or {}).get("changes") or []
        if changes and changes[-1].get("change") in ("started", "resumed", "suspended") and not k.get("expiry"):
            moving.append(k)
    reasons = []
    if not open_tasks and not moving:
        reasons.append("has no open task and no running or suspended clock")
    # Nothing recorded for longer than the case type allows (CAS-038).
    acts = [h.get("at", "") for h in case.get("stateHistory") or []]
    acts += [x.get("createdAt", "") for x in tasks] + [h.get("at", "") for x in tasks for h in x.get("stateHistory") or []]
    acts += [ch.get("at", "") for k in case.get("clocks") or [] for ch in (k.get("history") or {}).get("changes") or []]
    acts += [v.get("registeredAt", "") for e in c.exhibits.values() if e.get("caseId") == case["id"] for v in e.get("versions") or []]
    limit = add_duration(instant(max(acts)), t.get("stallAfter")) if t.get("stallAfter") and acts else None
    if t.get("stallAfter") and limit is None:
        fail(w, f"its case type gives the period {t.get('stallAfter')}, which is not a duration of DAT-020", "CAS-038")
    if limit and limit < instant(now):
        reasons.append(f"has had no recorded act for longer than {t.get('stallAfter')}")
    # Every open task waits past the deadline of its due clock (CAS-038).
    if open_tasks and all((due_date(c, case, x) or "9999") < today for x in open_tasks):
        reasons.append("has every open task past the deadline of its due clock")
    # A suspension outlived the time to respond of its cause (CAS-038).
    for k in case.get("clocks") or []:
        for x in k.get("suspensions") or []:
            if x.get("endedAt"):
                continue
            due = None
            if x.get("cause") == "task" or (x.get("cause") == "request" and x.get("causeId") in c.tasks):
                due = due_date(c, case, c.tasks.get(x.get("causeId")) or {"id": ""})
            elif x.get("cause") == "request":
                r = next((r for r in c.doc.get("informationRequests") or [] if r.get("id") == x.get("causeId")), {})
                due = (r.get("deadline") or {}).get("date")
            if due and due < today:
                reasons.append(f"has a suspension of the clock {k.get('code')} that outlived the time to respond of its cause")
    active = [f for f in case.get("flags") or [] if f.get("kind") == "stalled" and f.get("raisedAt", "") <= now
              and (not f.get("clearedAt") or f["clearedAt"] > now)]
    if reasons and not active:
        for r in reasons:
            fail(w, f"{r}, and no stalled flag", "CAS-038")
    if active and not reasons:
        fail(w, "keeps a stalled flag although a task or a clock moves it", "CAS-038")


def check_retention(c, case, w):
    r = case.get("retention") or {}
    closures = case.get("closures") or []
    if case.get("state") == "closed":
        if r.get("closedAt") != (closures[-1].get("at") if closures else None):
            fail(w, "records another closure date than its last closure", "CAS-114")
    elif r.get("closedAt"):
        fail(w, "is open and still records a closure date", "CAS-114")
    dates = [v.get("registeredAt", "")[:10] for e in c.exhibits.values() if e.get("caseId") == case["id"] for v in e.get("versions") or []]
    if dates and (not r.get("lastDocumentDate") or r["lastDocumentDate"] < max(dates)):
        fail(w, "records a last-document date before its most recent exhibit", "CAS-114")
    if r.get("disposedAt"):
        if case.get("state") != "closed":
            fail(w, "was disposed of while open", "CAS-116")
        if not r.get("tombstoneAt"):
            fail(w, "was disposed of without a tombstone", "CAS-116")
        if r.get("eligibleOn") and r["disposedAt"][:10] < r["eligibleOn"]:
            fail(w, "was disposed of before its schedule allowed it", "CAS-116")
        for h in c.holds:
            if h.get("caseId") == case["id"] and h.get("placedAt", "") <= r["disposedAt"] and (not h.get("releasedAt") or h["releasedAt"] > r["disposedAt"]):
                fail(w, f"was disposed of under the open hold {h.get('sourceRef')}", "CAS-115, CAS-116")


def reaches(t, p, cls):
    """Whether a visibility class of REG-070 reaches the role of a participant (CAS-073)."""
    role = p.get("role")
    return {"public": True,
            "parties": role in PARTY_SIDE_ROLES | STAFF_ROLES,
            "agency": role in STAFF_ROLES,
            "restricted": role in (t.get("restrictedRoles") or [])}.get(cls, False)


def disclosed_to(e, pid, by):
    for d in e.get("disclosures") or []:
        if d.get("participantId") == pid and d.get("at", "") <= by:
            return True
    return False


def supplied_by(c, e, pid):
    s = (e.get("provenance") or {}).get("suppliedByParticipantId")
    return s == pid or (s in c.parts and c.parts[s].get("principalParticipantId") == pid)


def withheld_by_order(c, e, at):
    for o in c.orders.values():
        if o.get("kind") in WITHHOLDING_ORDERS and e["id"] in (o.get("scopeIds") or []) and o.get("orderedAt", "") <= at \
                and (not o.get("endsAt") or o["endsAt"] > at):
            return True
    return False


def is_adverse(t, d):
    """A decision link is adverse unless its result kind is decided and its outcome is a full grant
    of its decision type, as APP-032 sets for a file (CAS-066)."""
    dt = next((x for x in t.get("decisionTypes") or [] if x.get("code") == d.get("decisionType")), {})
    return not (d.get("resultKind") == "decided" and d.get("outcome") in (dt.get("fullGrantOutcomes") or []))


def answer_windows(c, case, pid, at):
    """The instants before which an exhibit must reach a participant so that the participant could
    answer it before the instant at: the start of each clock that the participant owes and that
    ended by then, and the start of each held hearing session of the case (CAS-075)."""
    starts = []
    waived = {n.get("responseClockCode"): n["waivedAt"] for n in c.doc.get("noticesOfIntent") or []
              if n.get("caseId") == case["id"] and n.get("waivedAt") and pid in (n.get("addresseeParticipantIds") or [])}
    for k in case.get("clocks") or []:
        if k.get("owedByParticipantId") != pid:
            continue
        changes = (k.get("history") or {}).get("changes") or []
        stops = [ch.get("at", "") for ch in changes if ch.get("change") == "stopped"]
        end = min([x for x in stops + [(k.get("expiry") or {}).get("at", "9999"), waived.get(k.get("code"), "9999")] if x] or ["9999"])
        if changes and end <= at:
            starts.append(changes[0].get("at", ""))
    for h in c.hearings.values():
        if case["id"] in (h.get("caseIds") or []):
            starts += [x.get("startAt") for x in h.get("sessions") or [] if x.get("status") == "held" and x.get("startAt") and x["startAt"] <= at]
    return starts


def check_decisions(c, case, t, w):
    types = {d.get("code") for d in t.get("decisionTypes") or []}
    reg = c.item(t, "regimes", t.get("regimeRule")) or {}
    deemed = {k.get("deemedDecisionType"): k.get("code") for k in t.get("clocks") or [] if k.get("deemedDecisionType")}
    for d in case.get("decisionLinks") or []:
        at = d.get("linkedAt", "")
        adverse = is_adverse(t, d)
        if d.get("decisionType") not in types:
            fail(w, f"links a decision of the type {d.get('decisionType')}, which its case type does not list", "CAS-021, CAS-033")
        notices = []
        if adverse and reg.get("noticeOfIntent"):
            notices = [n for n in c.doc.get("noticesOfIntent") or [] if n.get("caseId") == case["id"] and n.get("sentAt", "") < at]
            if not notices:
                fail(w, "links an adverse decision without the notice of intent that its regime asks for", "CAS-066")
            for n in notices:
                clock = next((k for k in case.get("clocks") or [] if k.get("code") == n.get("responseClockCode")), None)
                ended = clock and ((clock.get("expiry") or {}).get("at", "9999") <= at)
                if not ended and not (n.get("waivedAt") and n["waivedAt"] <= at):
                    fail(w, "links an adverse decision before the time to respond to its notice of intent has ended", "CAS-066")
        # Who must have been able to answer each exhibit relied on: the addressees of a notice of
        # intent, and each affected party where the regime gives a chance to comment (CAS-075).
        answer = {pid for n in notices for pid in n.get("addresseeParticipantIds") or []}
        if reg.get("commentOpportunity"):
            answer |= {p["id"] for p in c.case_parts(case["id"]) if p.get("role") in AFFECTED_ROLES and valid_at(p, at)}
        for eid in d.get("reliedOnExhibitIds") or []:
            e = c.exhibits.get(eid)
            if e is None or e.get("caseId") != case["id"]:
                fail(w, f"relies on the exhibit {eid}, which the case does not hold", "CAS-075")
                continue
            if e.get("exclusion"):
                fail(w, f"relies on the excluded exhibit {e.get('number')}", "CAS-078")
            if withheld_by_order(c, e, at):
                continue
            for p in c.case_parts(case["id"]):
                if supplied_by(c, e, p["id"]):
                    continue
                if p.get("role") in AFFECTED_ROLES and valid_at(p, at) and not disclosed_to(e, p["id"], at):
                    fail(w, f"relies on the exhibit {e.get('number')}, which the {p.get('role')} never saw before the decision", "CAS-075")
                elif p["id"] in answer and not any(disclosed_to(e, p["id"], s) for s in answer_windows(c, case, p["id"], at)):
                    fail(w, f"relies on the exhibit {e.get('number')}, which the {p.get('role')} could not answer before the decision", "CAS-075")
        # A deemed record is the deemed decision of a clock that expired with a deemed effect before
        # the link, and it is decided (CAS-065, DEC-049).
        if d.get("deemed"):
            expired = [k for k in case.get("clocks") or [] if deemed.get(d.get("decisionType")) == k.get("code")
                       and (k.get("expiry") or {}).get("effect") in DEEMED_EFFECTS and (k.get("expiry") or {}).get("at", "9999") <= at]
            if not expired:
                fail(w, f"is marked deemed, but no clock of the case whose deemed decision type is {d.get('decisionType')} expired with a deemed effect before it", "CAS-065, DEC-049")
            if d.get("resultKind") != "decided":
                fail(w, f"is marked deemed with the result kind {d.get('resultKind')}, not decided", "CAS-065, DEC-049")
        # An expiry never decides: the case service neither links a decision at the expiry of a clock,
        # nor links on its own the deemed decision of a clock at any later instant (CAS-065).
        if d.get("linkedBy", {}).get("role") == "service":
            for k in case.get("clocks") or []:
                if (k.get("expiry") or {}).get("at") == at:
                    fail(w, f"linked a decision by the service at the expiry of the clock {k.get('code')}: an expiry never decides", "CAS-065")
            if d.get("decisionType") in deemed:
                fail(w, f"linked the deemed decision of the clock {deemed[d['decisionType']]} by the service", "CAS-065")


def check_clock(c, case, t, k, w):
    d = next((x for x in t.get("clocks") or [] if x.get("code") == k.get("code")), None)
    if d is None:
        fail(w, "is not a clock of the case type", "CAS-060")
        return
    for key in ("scope", "owedBy"):
        if k.get(key) != d.get(key):
            fail(w, f"has the {key} {k.get(key)}, but its case type says {d.get(key)}", "CAS-060")
    if k.get("owedBy") == "participant":
        p = c.parts.get(k.get("owedByParticipantId"))
        if not p or p.get("role") != d.get("owedByRole"):
            fail(w, f"is owed by a participant who is not the {d.get('owedByRole')}", "CAS-060")
    rule = c.item(t, "expiryEffects", d.get("expiryEffectRule"))
    if rule and k.get("expiryEffect") != rule.get("effect"):
        fail(w, f"states the expiry effect {k.get('expiryEffect')}, but its profile gives {rule.get('effect')}", "CAS-065")
    hist = k.get("history") or {}
    changes = hist.get("changes") or []
    if hist.get("code") != k.get("code"):
        fail(w, "has the history of another clock", "CAS-060")
    if not changes or changes[0].get("change") != "started":
        fail(w, "has a history that does not start with started", "CAS-060")
    for a, b in zip(changes, changes[1:]):
        if b.get("at", "") < a.get("at", ""):
            fail(w, "has changes out of order", "CAS-060")
    susp = k.get("suspensions") or []
    if susp and not d.get("suspensionAllowed"):
        fail(w, "is suspended, but its case type does not allow suspension", "CAS-062")
    starts = {s.get("startedAt") for s in susp}
    for ch in changes:
        if ch.get("change") == "suspended" and ch.get("at") not in starts:
            fail(w, f"stopped at {ch.get('at')} with no suspension record: no clock stops in silence", "CAS-062")
    for s in susp:
        if not any(ch.get("change") == "suspended" and ch.get("at") == s.get("startedAt") for ch in changes):
            fail(w, "records a suspension that its history does not show", "CAS-062")
        if s.get("endedAt"):
            # A suspension ends when the clock resumes, or when the clock stops at that instant with its
            # cause, such as the closure of the case; never with a resume that did not happen (CAS-064).
            ending = s.get("ending")
            if ending is None:
                fail(w, "records the end of a suspension without saying how it ended", "CAS-064")
            want = "stopped" if ending == "clock-stopped" else "resumed"
            if not any(ch.get("change") == want and ch.get("at") == s["endedAt"] for ch in changes):
                fail(w, "records the end of a suspension that its history does not show", "CAS-062")
            if ending == "clock-stopped" and (not s.get("endCause") or any(ch.get("change") == "resumed" and ch.get("at") == s["endedAt"] for ch in changes)):
                fail(w, "stopped at the end of a suspension without the cause of the stop, or with a resume", "CAS-064")
        if s.get("cause") == "request":
            if case.get("applicationFileId"):
                ok = any(r.get("id") == s.get("causeId") and r.get("fileId") == case["applicationFileId"] for r in c.doc.get("informationRequests") or [])
            else:
                tk = c.tasks.get(s.get("causeId")) or {}
                tt = next((x for x in t.get("taskTypes") or [] if x.get("code") == tk.get("type")), {})
                ok = tk.get("caseId") == case["id"] and tt.get("informationRequest")
            if not ok:
                fail(w, "names as the cause of a suspension a request that is not on record", "CAS-062, CAS-083")
        elif s.get("cause") == "task" and (c.tasks.get(s.get("causeId")) or {}).get("caseId") != case["id"]:
            fail(w, "names as the cause of a suspension a task that the case does not hold", "CAS-062")
        n = c.exhibits.get(s.get("noticeExhibitId"))
        if not n or n.get("caseId") != case["id"]:
            fail(w, "records a suspension without the notice sent to the participants", "CAS-062")
        for ch in changes:
            if ch.get("change") in ("stopped", "started") and s.get("startedAt", "") < ch.get("at", "") < s.get("endedAt", "9999"):
                fail(w, f"{ch.get('change')} at {ch.get('at')} during a recorded suspension", "CAS-064")
        e = k.get("expiry")
        if e and s.get("startedAt", "") <= e.get("at", "") < s.get("endedAt", "9999"):
            fail(w, "expired during a recorded suspension", "CAS-064")
    deadlines = (k.get("deadlineHistory") or []) + [k.get("deadline") or {}]
    for dl in deadlines:
        check_deadline(c, t, d, dl, w)
    tz = "UTC"
    cal = c.item(t, "calendars", d.get("calendar")) if d.get("calendar") else None
    if cal:
        tz = cal.get("timeZone", "UTC")
    ended = [s for s in susp if s.get("endedAt") and s.get("ending") != "clock-stopped"]
    if ended and d.get("suspensionEffect") == "pause":
        pause = sum((instant(s["endedAt"]).astimezone(ZoneInfo(tz)).date() - instant(s["startedAt"]).astimezone(ZoneInfo(tz)).date()).days for s in ended)
        cur = k.get("deadline") or {}
        comp = cur.get("computation")
        if comp and d.get("periodDays") and comp.get("periodDays", 0) < d["periodDays"] + pause:
            fail(w, f"kept running during {pause} suspended days: its deadline counts {comp.get('periodDays')} days, not {d['periodDays'] + pause}", "CAS-064")
        if not set(s["id"] for s in ended) <= set(cur.get("afterSuspensionIds") or []):
            fail(w, "has a current deadline that does not account for each ended suspension", "CAS-064")
    exts = k.get("extensions") or []
    if exts and not d.get("extensionAllowed"):
        fail(w, "is extended, but its case type does not allow extension", "CAS-063")
    erule = c.item(t, "extensionRules", d.get("extensionRule")) if d.get("extensionRule") else None
    for x in exts:
        if day(x.get("newDate")) <= day(x.get("previousDate")):
            fail(w, "records an extension that does not move the date later", "CAS-063")
        elif d.get("maxExtensionDays") and (day(x["newDate"]) - day(x["previousDate"])).days > d["maxExtensionDays"]:
            fail(w, f"is extended by more than the {d['maxExtensionDays']} days of its case type", "CAS-063")
        if erule and erule.get("noticeRequired") and (not x.get("noticeExhibitId") or not x.get("noticeSentAt")):
            fail(w, "is extended without the notice that its profile asks for", "CAS-063")
        if erule and erule.get("decisionRequired") and not x.get("decisionRecordId"):
            fail(w, "is extended without the decision record that its profile asks for", "CAS-063")
        if not any(dl.get("extensionId") == x.get("id") for dl in deadlines):
            fail(w, "records an extension that no deadline carries", "CAS-063")
    e = k.get("expiry")
    if e:
        dl = k.get("deadline") or {}
        end_of_day = datetime.combine(day(dl.get("date")) + timedelta(days=1), datetime.min.time(), ZoneInfo(tz)) if dl.get("date") else None
        if end_of_day and instant(e.get("at")) < end_of_day.astimezone(timezone.utc) - timedelta(hours=14):
            fail(w, "expired before the end of its deadline", "CAS-061, CAS-065")
        if e.get("effect") != k.get("expiryEffect"):
            fail(w, "states another effect at expiry than its profile gives", "CAS-065")
        if not any(ch.get("change") == "stopped" and ch.get("at") == e.get("at") for ch in changes):
            fail(w, "expired without a stop in its history", "CAS-065")


def check_deadline(c, t, d, dl, w):
    comp, refl = dl.get("computation"), dl.get("referral")
    if bool(comp) == bool(refl):
        fail(w, "has a deadline that is neither computed on a calendar nor set by a person after a referral", "CAS-061, CAS-013")
        return
    if refl:
        if (refl.get("setBy") or {}).get("role") != "staff":
            fail(w, "has a deadline set after a referral by someone other than staff", "CAS-013")
        return
    cal = c.item(t, "calendars", comp.get("calendar"))
    if cal is None:
        fail(w, f"computed a deadline on the calendar {comp.get('calendar')}, which no profile of its case type holds", "CAS-061")
        return
    if comp.get("calendarVersion") != cal.get("applicationsProfileVersion"):
        fail(w, "computed a deadline on another release of the calendar than its profile names", "CAS-061")
    if not cal.get("complete"):
        fail(w, f"computed a deadline on the calendar {cal.get('code')}, which its profile marks incomplete: a person sets it", "CAS-013")
    val = cal.get("validity") or {}
    if not (val.get("start", "") <= comp.get("startDate", "") and comp.get("date", "") < val.get("end", "9999")):
        fail(w, "computed a deadline outside the dates that its calendar covers", "CAS-013")
    if comp.get("periodDays") and (day(comp["startDate"]) + timedelta(days=comp["periodDays"])).isoformat() != comp.get("rawDate"):
        fail(w, "has a raw date that is not the start plus the period", "CAS-061, APP-055")
    if comp.get("date", "") < comp.get("rawDate", "") or comp.get("date") != dl.get("date"):
        fail(w, "has a deadline date that does not follow from its computation", "CAS-061")


def case_acts(c, case):
    """Each act on a case on record, as (instant, account): moves, decision links, owners and tasks."""
    acts = [(h.get("at", ""), (h.get("actor") or {}).get("actorId")) for h in case.get("stateHistory") or []]
    acts += [(d.get("linkedAt", ""), (d.get("linkedBy") or {}).get("actorId")) for d in case.get("decisionLinks") or []]
    acts += [(h.get("at", ""), (h.get("owner") or {}).get("actorId")) for h in case.get("ownerHistory") or []]
    for task in c.tasks.values():
        if task.get("caseId") == case["id"]:
            acts.append((task.get("createdAt", ""), task.get("assigneeActorId")))
            acts += [(h.get("at", ""), (h.get("actor") or {}).get("actorId")) for h in task.get("stateHistory") or []]
    return acts


def check_independence(c, case, t, w):
    reg = c.item(t, "regimes", t.get("regimeRule")) or {}
    staff = [p for p in c.case_parts(case["id"]) if p.get("role") in STAFF_ROLES]
    for r in case.get("refusedAssignments") or []:
        if r.get("ground") == "took-part-in-decision-under-review" and r.get("sourceCaseId") not in \
                [k.get("toCaseId") for k in c.links.values() if k.get("fromCaseId") == case["id"]]:
            fail(w, "refused an assignment for a decision under review that the case does not link", "CAS-056")
        if any(p.get("actorId") == r.get("actorId") and p.get("role") == r.get("role") and p.get("validity", {}).get("start", "") >= r.get("at", "")
               for p in staff):
            fail(w, f"assigned {r.get('actorId')} after it refused that assignment", "CAS-055, CAS-056")
    if not reg.get("independentReview"):
        return
    for k in c.links.values():
        if k.get("fromCaseId") != case["id"] or k.get("kind") not in INDEPENDENCE_LINKS or k.get("toCaseId") not in c.cases:
            continue
        # Taking part covers every staff role on the earlier case, interpreters and observers apart,
        # and each person that the decision record under challenge names (CAS-056).
        if not k.get("challengedDecisionActorIds"):
            fail(w, "links the decision under review without the persons that its record names", "CAS-056")
        earlier = {p.get("actorId") for p in c.case_parts(k["toCaseId"]) if p.get("role") in STAFF_ROLES}
        earlier |= set(k.get("challengedDecisionActorIds") or [])
        for p in staff:
            if p.get("actorId") in earlier:
                fail(w, f"assigned {p.get('actorId')} as {p.get('role')}, who took part in the decision under review", "CAS-056")
        for when, who in case_acts(c, case):
            if who in earlier:
                fail(w, f"{who} acted on the case at {when}, though it took part in the decision under review", "CAS-056")


def check_participants(c):
    for p in c.parts.values():
        w = f"{c.where}: participant {p.get('id')}"
        case = c.cases.get(p.get("caseId"))
        if case is None:
            fail(w, "belongs to no case of the file", "CAS-050")
            continue
        t = c.ctype(case) or {}
        if p.get("role") not in (t.get("roles") or []):
            fail(w, f"has the role {p.get('role')}, which its case type does not list", "CAS-051")
        if p.get("role") in STAFF_ROLES and not p.get("actorId"):
            fail(w, f"is staff in the role {p.get('role')} without the account of the person", "CAS-050")
        if p.get("role") not in STAFF_ROLES and not p.get("partyId"):
            fail(w, f"has the role {p.get('role')} without a party", "CAS-050")
        v = p.get("validity") or {}
        if v.get("end") and v["end"] < v.get("start", ""):
            fail(w, "ends before it starts", "CAS-050, DMO-023")
        if p.get("role") in ("representative", "designated-representative"):
            rep = p.get("representation")
            if not p.get("principalParticipantId") or p["principalParticipantId"] not in c.parts or not rep:
                fail(w, "acts for no participant on record, or under no representation", "CAS-052")
                continue
            if rep.get("kind") == "iam-representation" and not rep.get("representationId"):
                fail(w, "acts under a representation of the identity specification without its id", "CAS-052")
            if rep.get("kind") in ("statutory", "appointment") and not rep.get("legalSource"):
                fail(w, "acts on a statutory basis or an appointment without its legal source", "CAS-052")
            rule = c.item(t, "representationRules", t.get("representationRule")) if t.get("representationRule") else None
            if rule:
                if rep.get("category") not in (rule.get("categories") or []):
                    fail(w, f"acts as {rep.get('category')}, which the rule {rule.get('code')} of the profile does not allow", "CAS-052")
                if rep.get("paid") and rep.get("category") not in (rule.get("paidCategories") or []):
                    fail(w, f"acts for pay as {rep.get('category')}, which the rule {rule.get('code')} of the profile does not allow", "CAS-052")
        if p.get("needsDesignatedRepresentative"):
            rule = c.item(t, "designatedRepresentativeRules", t.get("designatedRepresentativeRule"))
            if rule is None or p["needsDesignatedRepresentative"] not in (rule.get("grounds") or []):
                fail(w, "needs a designated representative under no rule of its profiles", "CAS-053")
                continue
            steps = []
            if "decision" in rule.get("before") or []:
                steps += [d.get("linkedAt") for d in case.get("decisionLinks") or []]
            if "hearing" in rule.get("before") or []:
                steps += [s.get("startAt") for h in c.hearings.values() if case["id"] in (h.get("caseIds") or [])
                          for s in h.get("sessions") or [] if s.get("status") == "held" and s.get("startAt")]
            dr = [q for q in c.parts.values() if q.get("role") == "designated-representative" and q.get("principalParticipantId") == p["id"]]
            for at in steps:
                if not any(valid_at(q, at) for q in dr):
                    fail(w, f"had no designated representative at {at}", "CAS-053")
    for a in c.doc.get("accommodationRequests") or []:
        w = f"{c.where}: accommodation request {a.get('id')}"
        p = c.parts.get(a.get("participantId"))
        case = c.cases.get(a.get("caseId"))
        if p is None or case is None or p.get("caseId") != a.get("caseId"):
            fail(w, "names a participant of another case", "CAS-057")
            continue
        if a.get("outcome") in ("refused", "partly-granted") and not a.get("reason"):
            fail(w, "refuses a measure without a reason", "CAS-057")
        if a.get("outcome") != "pending" and (not a.get("decidedAt") or not a.get("decidedBy")):
            fail(w, "was decided without who decided and when", "CAS-057")
        for code in a.get("affectedClockCodes") or []:
            if code not in [k.get("code") for k in case.get("clocks") or []]:
                fail(w, f"affects the clock {code}, which the case does not hold", "CAS-057")
        if a.get("outcome") in ("granted", "partly-granted") and a.get("measure") == "written-contact-only":
            for e in c.exhibits.values():
                for d in e.get("disclosures") or []:
                    if d.get("participantId") == p["id"] and d.get("channel") == "telephone" and d.get("at", "") >= a.get("decidedAt", ""):
                        fail(w, f"granted written contact only, yet the exhibit {e.get('number')} went to the person by telephone", "CAS-057")


def check_recusals(c):
    for r in c.doc.get("recusals") or []:
        w = f"{c.where}: recusal {r.get('id')}"
        case = c.cases.get(r.get("caseId"))
        if case is None:
            fail(w, "belongs to no case of the file", "CAS-054")
            continue
        if r.get("kind") == "requested" and not r.get("requestedByParticipantId"):
            fail(w, "was requested by no participant on record", "CAS-054")
        if r.get("kind") == "declared" and r.get("outcome") != "upheld":
            fail(w, "is a declaration, which takes effect at once", "CAS-054")
        if r.get("outcome") != "pending" and not r.get("decidedAt"):
            fail(w, "has an outcome without its date", "CAS-054")
        if r.get("kind") == "requested" and r.get("outcome") not in ("pending", "withdrawn") and not r.get("decidedBy"):
            fail(w, "has a decision on a request without who decided it", "CAS-054")
        if r.get("outcome") != "upheld":
            continue
        actor, at = r.get("actorId"), r.get("decidedAt", r.get("at", ""))
        for when, who in case_acts(c, case):
            if who == actor and when > at:
                fail(w, f"{actor} acted on the case at {when}, after the recusal", "CAS-055")
        for p in c.case_parts(case["id"]):
            if p.get("actorId") == actor and p.get("role") in STAFF_ROLES and (not p.get("validity", {}).get("end") or p["validity"]["end"] > at):
                fail(w, f"{actor} keeps the role {p.get('role')} on the case after the recusal", "CAS-055")


def check_notices(c):
    for n in c.doc.get("noticesOfIntent") or []:
        w = f"{c.where}: notice of intent {n.get('id')}"
        case = c.cases.get(n.get("caseId"))
        if case is None:
            fail(w, "belongs to no case of the file", "CAS-066")
            continue
        t = c.ctype(case) or {}
        reg = c.item(t, "regimes", n.get("regimeRule"))
        if reg is None or not reg.get("noticeOfIntent"):
            fail(w, f"names the regime rule {n.get('regimeRule')}, which asks for no notice of intent", "CAS-066")
        clock = next((k for k in case.get("clocks") or [] if k.get("code") == n.get("responseClockCode")), None)
        if clock is None or clock.get("owedBy") != "participant":
            fail(w, "gives no time to respond: its response clock is not a clock of the case owed by a participant", "CAS-066")
        for pid in n.get("addresseeParticipantIds") or []:
            for eid in [n.get("noticeExhibitId")] + (n.get("complaintExhibitIds") or []):
                e = c.exhibits.get(eid)
                if e is None or not disclosed_to(e, pid, n.get("sentAt", "")):
                    fail(w, f"did not disclose {e.get('number') if e else eid} to its addressee when it was sent", "CAS-066")
        for eid in n.get("responseExhibitIds") or []:
            if eid not in c.exhibits:
                fail(w, f"names the response {eid}, which the file does not hold", "CAS-066, CAS-076")


def check_exhibits(c):
    numbers = {}
    for e in c.exhibits.values():
        w = f"{c.where}: exhibit {e.get('number')}"
        case = c.cases.get(e.get("caseId"))
        if case is None:
            fail(w, "belongs to no case of the file", "CAS-070")
            continue
        t = c.ctype(case) or {}
        key = (e["caseId"], e.get("number"))
        if key in numbers:
            fail(w, "has the number of another exhibit of the case", "CAS-070")
        numbers[key] = e
        if e.get("kind") == "working-note" and not e.get("promotedFromNoteId"):
            fail(w, "is a working note that nobody promoted", "CAS-077")
        if e.get("kind") not in (t.get("exhibitKinds") or []):
            fail(w, f"has the kind {e.get('kind')}, which its case type does not list", "CAS-070")
        versions = e.get("versions") or []
        if [v.get("version") for v in versions] != list(range(1, len(versions) + 1)):
            fail(w, "has versions that are not numbered from 1 in order", "CAS-070")
        prov = e.get("provenance") or {}
        if prov.get("producedBy") == "system" and (not prov.get("system") or not prov.get("systemVersion")):
            fail(w, "is machine output without the system and the version that produced it", "CAS-071")
        sp = prov.get("suppliedByParticipantId")
        if sp and (sp not in c.parts or c.parts[sp].get("caseId") != e["caseId"]):
            fail(w, "was supplied by a participant of another case", "CAS-071")
        att = e.get("applicationAttachment")
        if att:
            if not case.get("applicationFileId"):
                fail(w, "stands for an attachment of an application, but no application opened its case", "CAS-072")
            if att.get("digest") not in [v.get("digest") for v in versions]:
                fail(w, "does not hold the digest of the attachment that it stands for", "CAS-072")
        rend = {r.get("id"): r for r in e.get("renditions") or []}
        for r in rend.values():
            src = next((v for v in versions if v.get("version") == r.get("ofVersion")), None)
            if src is None:
                fail(w, f"has a rendition of version {r.get('ofVersion')}, which the exhibit no longer holds", "CAS-074")
            elif r.get("digest") in [v.get("digest") for v in versions] or r.get("documentUri") in [v.get("documentUri") for v in versions]:
                fail(w, "has a redacted rendition that replaces its original", "CAS-074")
            if r.get("kind") == "redacted":
                if not r.get("redactions"):
                    fail(w, "has a redacted rendition that lists no redaction", "CAS-074")
                for x in r.get("redactions") or []:
                    if x.get("basis") not in (t.get("redactionBases") or []):
                        fail(w, f"has a redaction on the basis {x.get('basis')}, which its case type does not allow", "CAS-074")
        for d in e.get("disclosures") or []:
            p = c.parts.get(d.get("participantId"))
            if p is None or p.get("caseId") != e["caseId"]:
                fail(w, "was disclosed to a participant of another case", "CAS-073")
                continue
            if d.get("renditionId") and d["renditionId"] not in rend:
                fail(w, "was disclosed in a rendition that it does not hold", "CAS-074")
            # The class of the version, or of the rendition disclosed, must reach the role (CAS-073).
            cls = (rend.get(d.get("renditionId")) or {}).get("visibility") or e.get("visibility")
            if not reaches(t, p, cls) and not (d.get("renditionId") and d.get("allowedByDecisionRecordId")):
                fail(w, f"went to the {p.get('role')}, whose role the class {cls} does not reach", "CAS-073")
            if not d.get("renditionId") and any(r.get("kind") == "redacted" for r in rend.values()) and p.get("role") not in AFFECTED_ROLES:
                fail(w, f"went whole to the {p.get('role')}, although a redacted rendition exists", "CAS-074")
        nid = e.get("promotedFromNoteId")
        if nid:
            n = c.notes.get(nid)
            if n is None or n.get("promotedToExhibitId") != e["id"] or not n.get("promotedAt"):
                fail(w, "names a working note that does not record its promotion", "CAS-077")
    for n in c.notes.values():
        if n.get("promotedToExhibitId") and n["promotedToExhibitId"] not in c.exhibits:
            fail(f"{c.where}: note {n.get('id')}", "was promoted to an exhibit that the file does not hold", "CAS-077")


def check_tasks(c):
    for t in c.tasks.values():
        w = f"{c.where}: task {t.get('id')}"
        case = c.cases.get(t.get("caseId"))
        if case is None:
            fail(w, "belongs to no case of the file", "CAS-080")
            continue
        types = {x.get("code"): x for x in (c.ctype(case) or {}).get("taskTypes") or []}
        tt = types.get(t.get("type"))
        if tt is None:
            fail(w, f"has the type {t.get('type')}, which its case type does not list", "CAS-080, CAS-082")
            continue
        hist = t.get("stateHistory") or []
        if hist and hist[-1].get("state") != t.get("state"):
            fail(w, "is in another state than its last move", "CAS-080")
        if t.get("state") == "completed" and not t.get("outcome"):
            fail(w, "was completed without an outcome code", "CAS-080")
        if tt.get("consultation") and t.get("state") == "completed" and not t.get("responseExhibitId"):
            fail(w, "is a consultation that was completed without the opinion received", "CAS-083")
        if not t.get("assigneeRole") and not t.get("assigneeActorId"):
            fail(w, "has no assignee by role or by person", "CAS-080")
        if tt.get("informationRequest"):
            # In a case that no application opened, a request for information is a task with the
            # request and the reply as exhibits and a due clock owed by the party (CAS-083).
            if case.get("applicationFileId"):
                fail(w, "asks for information in a case that an application opened, outside APP-050", "CAS-040, CAS-083")
            asked = [p for p in c.case_parts(case["id"]) if p.get("role") == t.get("assigneeRole") and p.get("partyId")]
            req = c.exhibits.get(t.get("requestExhibitId"))
            if not asked or req is None or not any(disclosed_to(req, p["id"], t.get("createdAt", "9999")[:10] + "T23:59:59Z") for p in asked):
                fail(w, "asks for information without the request as an exhibit disclosed to the party in its role", "CAS-083")
            k = next((k for k in case.get("clocks") or [] if k.get("code") == t.get("dueClockCode")), None)
            if k is None or k.get("owedBy") != "participant" or k.get("owedByParticipantId") not in [p["id"] for p in asked]:
                fail(w, "asks for information without a due clock that the party owes", "CAS-083")
            if t.get("state") == "completed" and t.get("responseExhibitId") not in c.exhibits:
                fail(w, "completed a request for information without the reply as an exhibit", "CAS-083")


def check_hearings(c):
    for h in c.hearings.values():
        w = f"{c.where}: hearing {h.get('id')}"
        cases = [c.cases.get(x) for x in h.get("caseIds") or []]
        if not cases or None in cases:
            fail(w, "hears a case that the file does not hold", "CAS-090")
            continue
        t = c.ctype(cases[0]) or {}
        pol = c.item(t, "hearingPolicies", t.get("hearingPolicy")) if t.get("hearingPolicy") else None
        if pol is None:
            fail(w, "belongs to a case type with no hearing policy of its profiles", "CAS-090, CAS-092")
            continue
        if h.get("format") not in (pol.get("formats") or []):
            fail(w, f"takes the format {h.get('format')}, which the policy {pol.get('code')} does not allow", "CAS-092")
        chooser = c.parts.get(h.get("formatChosenByParticipantId"))
        if chooser and chooser.get("role") != pol.get("formatChosenByRole"):
            fail(w, f"took the format that the {chooser.get('role')} chose, but its policy leaves the choice to another", "CAS-092")
        if h.get("publicity") != pol.get("publicityDefault"):
            order = c.orders.get(h.get("publicityOrderId"))
            if h.get("publicity") in ("private", "partly-private"):
                if not order or order.get("kind") != "in-camera" or h["id"] not in (order.get("scopeIds") or []):
                    fail(w, f"is {h.get('publicity')} without an in camera order, though its policy makes hearings {pol.get('publicityDefault')}", "CAS-093")
            elif not h.get("publicityDecisionRecordId"):
                fail(w, f"is public without a decision, though its policy makes hearings {pol.get('publicityDefault')}", "CAS-093")
        sessions = {s.get("id"): s for s in h.get("sessions") or []}
        for s in sessions.values():
            if h.get("format") != "written" and not s.get("bookingId"):
                fail(w, f"has the session {s.get('id')} with no booking of the appointments specification", "CAS-091")
            if s.get("status") == "held" and not s.get("attendance"):
                fail(w, f"held the session {s.get('id')} without its attendance", "CAS-096")
            for a in s.get("attendance") or []:
                if a.get("participantId") not in c.parts:
                    fail(w, "records the attendance of a participant that the file does not hold", "CAS-096")
            for pid in s.get("panelParticipantIds") or []:
                if (c.parts.get(pid) or {}).get("role") not in ("member", "decision-maker"):
                    fail(w, "seats a panel member who is not a member or a decision-maker", "CAS-090")
        for a in h.get("adjournments") or []:
            s = sessions.get(a.get("sessionId"))
            if s is None or s.get("status") not in ("adjourned", "cancelled"):
                fail(w, "records an adjournment of a session that it does not show as adjourned", "CAS-097")
            if a.get("newSessionId") and a["newSessionId"] not in sessions:
                fail(w, "moves an adjourned session to a session that it does not hold", "CAS-097")
        for i in h.get("interpretation") or []:
            if i.get("provided") and (c.parts.get(i.get("interpreterParticipantId")) or {}).get("role") != "interpreter":
                fail(w, "provided interpretation without an interpreter on record", "CAS-095")
        if h.get("status") == "held" and pol.get("recordingRequired"):
            rec = [c.exhibits.get(x) for x in h.get("recordingExhibitIds") or []]
            if not rec or any(r is None or r.get("kind") not in ("recording", "transcript") for r in rec):
                fail(w, "was held without the recording that its policy asks for", "CAS-098")
        if h.get("status") == "held" and h.get("minutesExhibitId") and h["minutesExhibitId"] not in c.exhibits:
            fail(w, "names minutes that the file does not hold", "CAS-098")
    for o in c.orders.values():
        w = f"{c.where}: confidentiality order {o.get('id')}"
        case = c.cases.get(o.get("caseId"))
        if case is None:
            fail(w, "belongs to no case of the file", "CAS-094")
            continue
        t = c.ctype(case) or {}
        if o.get("ground") not in (t.get("orderGrounds") or []):
            fail(w, f"rests on the ground {o.get('ground')}, which its case type does not allow", "CAS-094")
        targets = {"hearing": c.hearings, "exhibit": c.exhibits, "participant-identity": c.parts}.get(o.get("scope"))
        for x in o.get("scopeIds") or []:
            if targets is not None and x not in targets:
                fail(w, f"covers {x}, which the file does not hold", "CAS-094")
        pol = c.item(t, "hearingPolicies", t.get("hearingPolicy")) if t.get("hearingPolicy") else None
        decided = [d.get("decisionRecordId") for d in case.get("decisionLinks") or [] if d.get("resultKind") == "decided"]
        if pol and pol.get("ordersStatedInDecision") and decided and o.get("statedInDecisionRecordId") not in decided:
            fail(w, "is not stated in the decision, though the hearing policy asks for it", "CAS-094")


def check_links(c):
    for k in c.links.values():
        w = f"{c.where}: case link {k.get('id')}"
        frm = c.cases.get(k.get("fromCaseId"))
        if frm is None:
            fail(w, "starts from a case that the file does not hold", "CAS-100")
            continue
        if bool(k.get("toCaseId")) == bool(k.get("toExternal")):
            fail(w, "points to neither one case here nor one case at another body", "CAS-100, CAS-102")
        to = c.cases.get(k.get("toCaseId"))
        if k.get("toCaseId") and to is None:
            fail(w, "points to a case that the file does not hold", "CAS-100")
        if k.get("endedByLinkId") and k["endedByLinkId"] not in c.links:
            fail(w, "is ended by a link that the file does not hold", "CAS-100")
        if k.get("kind") in REVIEW_LINKS and to is not None:
            if k.get("decisionRecordId") not in [d.get("decisionRecordId") for d in to.get("decisionLinks") or []]:
                fail(w, "challenges no decision record of the case that it reviews", "CAS-101")
            hist = to.get("stateHistory") or []
            for a, b in zip(hist, hist[1:]):
                if a.get("state") == "closed" and b.get("at", "") >= k.get("createdAt", ""):
                    fail(w, "reopened the case that it reviews, instead of handling the review in its own case", "CAS-101")
        if k.get("kind") == "merged-into":
            closes = [x for x in frm.get("closures") or [] if x.get("reason") == "merged"]
            if not closes or closes[-1].get("mergedIntoCaseId") != k.get("toCaseId"):
                fail(w, "merges a case that did not close for the reason merged into that case", "CAS-103")
            if (k.get("createdBy") or {}).get("role") == "service":
                fail(w, "merged two cases without a person: a duplicate is flagged, never merged on its own", "CAS-104")
    for case in c.cases.values():
        if case.get("possibleDuplicateOf") and case["possibleDuplicateOf"] not in c.cases:
            fail(f"{c.where}: case {case.get('reference')}", "is flagged as a duplicate of a case that the file does not hold", "CAS-104")


def check_batches(c):
    for b in c.doc.get("batchReviews") or []:
        w = f"{c.where}: batch review {b.get('id')}"
        tasks = [c.tasks.get(x) for x in b.get("taskIds") or []]
        if None in tasks:
            fail(w, "names a task that the file does not hold", "CAS-106")
            continue
        at = b.get("openedAt", "")
        # Each found case gets its review on itself while no decision record decided it, or in a new
        # review case linked to it and to the record under challenge; never by a reopening (CAS-106).
        review_of = {}
        for r in b.get("reviewCaseIds") or []:
            links = [k for k in c.links.values() if k.get("fromCaseId") == r and k.get("kind") in REVIEW_LINKS and k.get("toCaseId") in c.cases]
            if r not in c.cases or len(links) != 1:
                fail(w, f"names the review case {r}, which does not link one case under review", "CAS-101, CAS-106")
                continue
            review_of[r] = links[0]["toCaseId"]
        per_case = {}
        for t in tasks:
            if t.get("batchReviewId") != b["id"]:
                fail(w, f"names the task {t.get('id')}, which does not name the batch", "CAS-106")
            per_case.setdefault(review_of.get(t.get("caseId"), t.get("caseId")), []).append(t)
        if sorted(per_case) != sorted(b.get("caseIds") or []) or any(len(v) != 1 for v in per_case.values()):
            fail(w, "does not open exactly one review task on each case that it found", "CAS-105, CAS-106")
        for cid in b.get("caseIds") or []:
            case = c.cases.get(cid)
            if case is None:
                fail(w, f"found the case {cid}, which the file does not hold", "CAS-106")
                continue
            hist = case.get("stateHistory") or []
            decided = any(h.get("state") == "decided" and h.get("at", "") < at for h in hist)
            if not decided:
                continue
            if any(t.get("caseId") == cid for t in per_case.get(cid) or []):
                fail(w, f"reviews the decided case {case.get('reference')} in that case, instead of a new linked review case", "CAS-101, CAS-106")
            for a, n in zip(hist, hist[1:]):
                if a.get("state") == "closed" and n.get("at", "") >= at:
                    fail(w, f"reopened the decided case {case.get('reference')} instead of opening a linked review case", "CAS-101, CAS-106")


def check_projections(c):
    seen = set()
    for p in c.doc.get("statusProjections") or []:
        case = c.cases.get(p.get("caseId"))
        w = f"{c.where}: status projection of {p.get('reference')}"
        if case is None:
            fail(w, "shows a case that the file does not hold", "CAS-041")
            continue
        seen.add(case["id"])
        if case.get("applicationFileId"):
            fail(w, "shows a case that an application opened; the applicant sees the projection of the application", "CAS-040, CAS-041")
        if p.get("reference") != case.get("reference"):
            fail(w, "shows another reference than that of the case", "CAS-041")
        want = CASE_LABELS.get(case.get("state"))
        # The projection shows the subject of the case what it owes (CAS-041).
        owed = [k for k in case.get("clocks") or [] if k.get("owedBy") == "participant" and not k.get("expiry")
                and (c.parts.get(k.get("owedByParticipantId")) or {}).get("partyId") in (case.get("subjectPartyIds") or [])
                and ((k.get("history") or {}).get("changes") or [{}])[-1].get("change") in ("started", "resumed")]
        if case.get("state") in ("open", "in-progress", "awaiting-decision") and owed:
            want = "action-needed"
        if p.get("label") != want:
            fail(w, f"shows the label {p.get('label')} for a case in the state {case.get('state')}; the label is {want}", "CAS-041")
    for case in c.cases.values():
        if not case.get("applicationFileId") and case["id"] not in seen:
            fail(f"{c.where}: case {case.get('reference')}", "no application opened it, and it has no status projection", "CAS-041")
    for s in c.doc.get("applicationStatus") or []:
        w = f"{c.where}: projection of the application {s.get('reference')}"
        case = next((x for x in c.cases.values() if x.get("applicationFileId") == s.get("fileId")), None)
        if case is None:
            fail(w, "shows an application that opened no case of the file", "CAS-040")
            continue
        open_req = [r for r in c.doc.get("informationRequests") or [] if r.get("fileId") == s.get("fileId") and r.get("status") == "open"]
        want = "action-needed" if open_req else APP_LABELS.get(case.get("state"))
        if s.get("label") != want:
            fail(w, f"shows {s.get('label')}, but the case feeds {want}", "CAS-040")


def check_access(c):
    for a in c.doc.get("accessEvents") or []:
        w = f"{c.where}: access event {a.get('id')}"
        if a.get("caseId") not in c.cases:
            fail(w, "reads a case that the file does not hold", "CAS-111")
            continue
        if a.get("exhibitId") and (c.exhibits.get(a["exhibitId"]) or {}).get("caseId") != a["caseId"]:
            fail(w, "reads an exhibit of another case", "CAS-111")
        holds = any(p.get("actorId") == a.get("actorId") and valid_at(p, a.get("at", "")) for p in c.case_parts(a["caseId"]))
        if holds != a.get("holdsRoleOnCase"):
            fail(w, f"says that the reader {'holds' if a.get('holdsRoleOnCase') else 'holds no'} role on the case, which the participants contradict", "CAS-111")
    for h in c.holds:
        if h.get("caseId") not in c.cases:
            fail(f"{c.where}: hold {h.get('id')}", "holds a case that the file does not hold", "CAS-115")
        if h.get("releasedAt") and not h.get("releasedBy"):
            fail(f"{c.where}: hold {h.get('id')}", "was released by nobody on record", "CAS-115")


# ---------------------------------------------------------------------------------------------
# Events, features, digests and domains


# The instant of each act, by the slot that holds its acting party: the authorization engine
# answers before the act, so authorityCheckedAt is never later (CAS-110, APP-070).
ACT_INSTANTS = {"actor": ("at", "startedAt"), "linkedBy": ("linkedAt",), "decidedBy": ("decidedAt", "at"),
                "setBy": ("setAt",), "by": ("at",), "author": ("at", "createdAt"), "suppliedBy": ("receivedAt",),
                "addedBy": ("createdAt",), "orderedBy": ("orderedAt",), "createdBy": ("createdAt",),
                "openedBy": ("openedAt",), "placedBy": ("placedAt",), "releasedBy": ("releasedAt",)}


def check_authority_checks(c):
    def walk(obj, path):
        if isinstance(obj, list):
            for i, x in enumerate(obj):
                walk(x, f"{path}[{i}]")
            return
        if not isinstance(obj, dict):
            return
        for key, v in obj.items():
            if key in ACT_INSTANTS and isinstance(v, dict) and v.get("authorityCheckedAt"):
                act = next((obj[k] for k in ACT_INSTANTS[key] if isinstance(obj.get(k), str)), None)
                if act and instant(v["authorityCheckedAt"]) > instant(act):
                    fail(c.where, f"{path}.{key} has its authority checked at {v['authorityCheckedAt']}, after the act at {act}", "CAS-110, APP-070")
            walk(v, f"{path}.{key}")
    walk(c.doc, "$")


def check_events(root, cases):
    schemas = {}
    for path in sorted(glob.glob(os.path.join(root, "registry", "events", "*.schema.json"))):
        s = load(path)
        schemas[s.get("title")] = s
        if not re.fullmatch(r"org\.fpsot\.case\.[a-z0-9-]+\.[a-z0-9-]+", s.get("title", "")):
            fail(os.path.relpath(path, root), "its type is not of the form org.fpsot.case.<resource>.<event>", "NAM-050")
    for path in sorted(glob.glob(os.path.join(root, "examples", "*", "events", "*.json"))):
        where = os.path.relpath(path, root)
        e = load(path)
        s = schemas.get(e.get("type"))
        if s is None:
            fail(where, f"the type {e.get('type')} has no schema in registry/events/", "API-103, CAS-121")
            continue
        for k in ("specversion", "id", "source", "type", "time", "subject", "dataschema"):
            if k not in e:
                fail(where, f"lacks the attribute {k}", "API-101")
        json_schema_check(e.get("data"), s, where, "$.data", "CAS-121")
        data = e.get("data") or {}
        if e.get("subject") != data.get("caseId") or data.get("caseId") not in cases:
            fail(where, "its subject is not the id of a case of its example", "CAS-121")
        for k, v in data.items():
            if isinstance(v, str) and re.fullmatch(r"[0-9A-HJKMNP-TV-Z]{4}-[0-9A-HJKMNP-TV-Z]{4}-.", v):
                fail(where, f"$.data.{k} holds a reference number: events hold no personal value", "CAS-121")


def check_features(root):
    en = sorted(glob.glob(os.path.join(root, "examples", "features", "en", "*.feature")))
    fr = sorted(glob.glob(os.path.join(root, "examples", "features", "fr", "*.feature")))
    if [os.path.basename(p) for p in en] != [os.path.basename(p) for p in fr] or not en:
        fail("examples/features", "the English and French features are not the same files", "CAS-124")
        return
    for a, b in zip(en, fr):
        ta, tb = open(a, encoding="utf-8").read(), open(b, encoding="utf-8").read()
        tags = lambda t: re.findall(r"^\s*(@\S.*)$", t, re.M)
        quoted = lambda t: re.findall(r'"([^"]*)"', t)
        if tags(ta) != tags(tb):
            fail(os.path.relpath(b, root), "its tags differ from the English feature", "CAS-124")
        if quoted(ta) != quoted(tb):
            fail(os.path.relpath(b, root), "its quoted values differ from the English feature", "CAS-124")
        if len(re.findall(r"^\s*Scenario:", ta, re.M)) != len(re.findall(r"^\s*Scénario\s*:", tb, re.M)):
            fail(os.path.relpath(b, root), "has another number of scenarios than the English feature", "CAS-124")


def check_weak_digests_and_domains(root):
    for pattern in ("profiles/*.yaml", "registry/events/*.json", "model/case.yaml", "vocabularies/*.jsonld", "examples/*/*.json",
                    "examples/*/*.yaml", "examples/*/events/*.json", "examples/features/*/*.feature"):
        for path in sorted(glob.glob(os.path.join(root, pattern))):
            if WEAK_DIGEST.search(open(path, encoding="utf-8").read()):
                fail(os.path.relpath(path, root), "names a weak digest: MD5 and SHA-1 are not used at all", "APP-062")
    for path in sorted(glob.glob(os.path.join(root, "examples", "*", "*.json")) + glob.glob(os.path.join(root, "examples", "*", "events", "*.json"))):
        text = open(path, encoding="utf-8").read()
        for host in re.findall(r"https?://([^/\s\"\\#]+)", text):
            if not SYNTHETIC_HOST.search(host) and not LAW_HOST.match(host) and host != "fpsot.org":
                fail(os.path.relpath(path, root), f"links to {host}, which is not a domain reserved for documentation", "CAS-125")
        for tel in re.findall(r"tel:(\+[0-9-]+)", text):
            if not re.search(r"555-01[0-9]{2}$", tel):
                fail(os.path.relpath(path, root), f"gives the number {tel}, which is not a fictional number", "CAS-125")


def main():
    root = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), ".."))
    model = Model(os.path.join(root, "model", "case.yaml"))
    profiles = check_profiles(model, root)
    check_vocabularies(model, root)
    paths = sorted(glob.glob(os.path.join(root, "examples", "*", "case.json")))
    if len(paths) < 8:
        fail("examples", f"holds {len(paths)} examples, fewer than the eight of the conformance suite", "CAS-124")
    case_ids = set()
    for path in paths:
        where = os.path.relpath(path, root)
        doc = load(path)
        model.check(doc, "CaseContainer", where, "CAS-006")
        c = Ctx(where, doc, profiles)
        case_ids |= set(c.cases)
        check_case_types(c)
        check_cases(c)
        check_participants(c)
        check_recusals(c)
        check_notices(c)
        check_exhibits(c)
        check_tasks(c)
        check_hearings(c)
        check_links(c)
        check_batches(c)
        check_projections(c)
        check_access(c)
        check_authority_checks(c)
    check_events(root, case_ids)
    check_features(root)
    check_weak_digests_and_domains(root)
    for f in failures:
        print(f)
    if failures:
        print(f"{len(failures)} failure(s)")
        return 1
    print(f"ok: {len(paths)} examples, {len(profiles)} profiles")
    return 0


if __name__ == "__main__":
    sys.exit(main())
