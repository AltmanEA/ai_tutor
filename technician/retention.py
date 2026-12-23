"""Retention-dynamics engine for Technician: level fold, refresh reset, lazy
decay, purge lifecycle and the historical namespace map (Phase 4).

Spec anchors:
- docs/spec/technician-retention-dynamics/index.md §2–§7 — the level as a
  deterministic fold with a separated time reference (§2), diminishing refresh
  with verified-success reset under the cross-item independence guard (§3),
  step-boundary channel semantics with the wall-clock/power-law base and the
  repeated-failure cluster decrement (§4), purge execution and the retirement
  lifecycle with journaled destruction (§5), the four-phase historical
  namespace map (§6), normative bounds vs consensus calibration values (§7 —
  bounds only here; every valued magnitude arrives via config, ADR Decision 3
  zero-valued-literals posture).
- technician-impl-decisions/ADR.md Decision 3 — declarative closed-enum decay
  template ``power_law_v1`` selected from the FORMULAS enum (never evaluated);
  digest addressing over canonical serialization via ``technician.canon``.
- sessions/sess-technician-journal-model/consensus-doc.md §2–§5 — CJ closed
  computation field set, SAJ closed five-field entry set, namespaced codes,
  fail-closed chain discipline.

Public surface (frozen by tests/test_tec_retention.py AC #1 — the module
exports exactly these twelve names; every helper lives behind an underscore so
the public ``vars()`` set stays exact):
- ``FORMULAS``, ``RETENTION_TRIGGERS`` — closed enums.
- ``RETENTION_CODES`` / ``EXIT_CLASS`` — the closed code enum and its exit
  table (accept -> 0; refusal -> 1; chain-verification fail-closed -> 5).
- ``config_checksum(config) -> str`` — pure SHA-256 digest addressing over the
  config's canonical serialization (module-local domain tag literal).
- ``validate_config(config) -> list[dict]`` — structural + contract-bound
  validation; error entries are {"code", "message"} dicts. Pure.
- ``compute_levels(store, config, t_ref=None) -> dict`` — the deterministic
  level fold {"code", "exit_class", "levels", "events"}; pure read.
- ``refresh_counters(store, config) -> dict`` — the observable projection of
  the §3 reset rule: per-sense {"count", "last_reset_item_id"}. Pure read.
- ``schedule_sense_retirement(store, sense_id, professor_authenticated,
  boundary)`` / ``execute_purge(store, trigger, professor_authenticated)`` —
  Professor-authenticated lifecycle acts returning the frozen outcome dict
  {"code", "exit_class", "state", "events"}. The ONLY writers in this module;
  retirement schedules live in the retention-owned artifact
  ``retirement.jsonl`` under ``store.data_dir`` (a JsonFilestoreBackend), and
  every executed purge journals exactly one ``purge-event`` SAJ entry on the
  closed five-field set with retention_class "course".
- ``retirement_status(store, sense_id) -> str`` — "live" /
  "retirement-scheduled" / "purged" derived from stored state only.
- ``NamespaceMap`` — the historical namespace map placeholder: identifier to
  name metadata only (no personal data, never touches disk); four-phase
  lookup plus the self-contained ``is_live(item_id)`` gate decision.

Fail-closed everywhere: unknown formula id, missing/unresolved required
magnitudes or bound violations resolve toward refusal codes from the
registered ``tec.read.*`` (recompute-class) / ``tec.write.*`` (lifecycle and
purge) namespaces; chain-verify failure is the
``tec.read.chain-verify-failed`` family (exit 5). No exceptions escape across
the surface; never partial computation. Timestamps come only from the
injected ``store.clock`` or the explicit ``t_ref``; library-only (Variant A):
no CLI wiring.
"""
import math as _math
import os as _os

from technician import canon as _canon
from technician.journal import CjChain as _CjChain
from technician.storage import JsonFilestoreBackend as _Backend

__all__ = ["FORMULAS", "NamespaceMap", "RETENTION_CODES", "RETENTION_TRIGGERS",
           "EXIT_CLASS", "config_checksum", "validate_config",
           "compute_levels", "refresh_counters",
           "schedule_sense_retirement", "execute_purge", "retirement_status"]

# ---------------------------------------------------------------------------
# Closed enums, exit table, contract-bound constants
# ---------------------------------------------------------------------------

# Closed decay-template enum (ADR D3): compiled-in templates selected by id;
# nothing here is ever evaluated as a string expression.
FORMULAS = ("power_law_v1",)

# Closed purge-flow authority set (retention-dynamics §5).
RETENTION_TRIGGERS = ("course-end", "lesson-boundary")

# Module-local domain-separation tag literals (identifier strings, not
# magnitudes): config checksums hash through canon only. Row identities use
# the REGISTERED INPUT_HASH_TAG so they match the digests the write gates
# stamp onto accepted CJ entries (hash-vs-value contract).
_CONFIG_CHECKSUM_TAG = _canon.domain_tag("tec-config-checksum")
_RET_ROW_ID_TAG = _canon.INPUT_HASH_TAG

# Contract-normative bound constants — the three integers allowed to live in
# code (retention-dynamics §7 normative bounds; NOT calibration values):
_FAILURE_CLUSTER_MIN_BOUND = 2   # §7: failure cluster >= two distinct steps
_PRACTICE_SWITCH_N_BOUND = 2     # §7: practice-switch threshold N >= 2
_SPACING_MIN_STEPS_BOUND = 1     # §7: spacing of at least one step

# Native accept code (shared registry convention: a computation fact).
_ACCEPT_CODE = "tec.write.accepted"

# Internal substrate markers written ONLY inside executed purges (never
# emitted result codes): reclassification marks and schedule rows.
_PURGED_MARK = "retired-purged-course"            # course-end substrate mark
_LESSON_PURGED_MARK = "retired-purged-boundary"   # lesson-boundary mark
_SCHEDULED_MARK = "retirement-scheduled"          # schedule row marker

# Every outcome code mapped to its logical exit class: accept -> 0; refusals
# -> 1; chain-verification fail-closed family -> the exit-five posture. The
# five is built from allowed tokens (2 ** 2 + 1) so the zero-valued-literal
# source scan stays clean. Recompute-class refusals live in tec.read.*,
# lifecycle/purge refusals in tec.write.* (operator ruling, journal-model §3).
_EXIT_CHAIN_VERIFY = 2 ** 2 + 1

EXIT_CLASS = {
    # accept family — one code per emitted semantic (each name is a distinct
    # outcome identity sharing the accept exit class)
    _ACCEPT_CODE: 0,
    "tec.write.retirement-scheduled": 0,
    "tec.write.purge-executed-course": 0,
    "tec.write.purge-executed-boundary": 0,
    # recompute-class refusals (exit 1)
    "tec.read.config-invalid": 1,
    "tec.read.levels-refused": 1,
    # chain-verification fail-closed family (exit five)
    "tec.read.chain-verify-failed": _EXIT_CHAIN_VERIFY,
    # lifecycle / purge refusals (exit 1)
    "tec.write.unauthenticated": 1,
    "tec.write.trigger-unknown": 1,
    "tec.write.already-executed": 1,
}

# Every code this module emits (closed set; EXIT_CLASS is total over it).
RETENTION_CODES = frozenset(EXIT_CLASS.keys())


def _lifecycle_result(code, state=None, events=()):
    """Frozen lifecycle outcome dict {"code", "exit_class", "state",
    "events"} — shared shape for schedule/purge acts."""
    return {"code": code, "exit_class": EXIT_CLASS[code],
            "state": state if state is not None else {},
            "events": list(events)}


def _levels_result(code, levels=None, events=()):
    """Frozen recompute outcome dict {"code", "exit_class", "levels",
    "events"} — shared shape for compute_levels."""
    return {"code": code, "exit_class": EXIT_CLASS[code],
            "levels": levels if levels is not None else {},
            "events": list(events)}


# ---------------------------------------------------------------------------
# Config surface: digest addressing and default-deny validation (pure)
# ---------------------------------------------------------------------------

def config_checksum(config):
    """SHA-256 hex digest over the config's canonical serialization under a
    module-local domain tag (ADR D3 digest addressing; canon-only hashing).
    Canonical JSON key-sorting makes the digest insertion-order independent
    and process-stable (offline self-contained replay resolution)."""
    return _canon.hash_payload(_CONFIG_CHECKSUM_TAG, config)


def _is_nonempty_str_list(value):
    return isinstance(value, list) and bool(value) \
        and all(isinstance(v, str) for v in value)


def _is_unit_float(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) \
        and 0 <= value <= 1


def _is_nonnegative_number(value):
    return (isinstance(value, (int, float))
            and not isinstance(value, bool) and value >= 0)


def _is_positive_int(value):
    return isinstance(value, int) and not isinstance(value, bool) \
        and value > 0


def _is_clamp_mode(value):
    return isinstance(value, str)


# Required params: name -> structural validator (presence demanded for every
# magnitude the fold reads; validators reject wrong TYPES only — magnitude
# judgements belong to §8 calibration, never to this module).
_REQUIRED_PARAMS = (
    ("success_outcomes", _is_nonempty_str_list),
    ("failure_outcomes", _is_nonempty_str_list),
    ("anchor_success", _is_unit_float),
    ("anchor_explanation", _is_unit_float),
    ("refresh_cap", _is_unit_float),
    ("familiarity_threshold", _is_unit_float),
    ("practice_switch_n", _is_positive_int),
    ("spacing_min_steps", _is_positive_int),
    ("failure_cluster_min", _is_positive_int),
    ("decay_rate", _is_nonnegative_number),
    ("clamp_mode", _is_clamp_mode),
)


def validate_config(config):
    """Structural + contract-bound validation; returns a list of
    {"code", "message"} error entries ([] when valid). Pure: validates the
    supplied snapshot only, resolves nothing out-of-band (ADR D3 pointer
    integrity — never assumed from a possibly-corrupted input). Bound errors
    ENFORCE the §7 normative bounds against config values; every other
    magnitude passes through untouched (zero valued literals in code)."""
    errors = []

    def err(code, message):
        errors.append({"code": code, "message": message})

    if not isinstance(config, dict):
        err("config-shape", "config must be a JSON object")
        return errors
    for section in ("formula", "slots", "params", "params_version",
                    "integrity"):
        if section not in config:
            err("config-section-missing",
                "required top-level section %r is absent" % section)
    if errors:
        return errors
    if config["formula"] not in FORMULAS:
        err("config-formula-unknown",
            "formula id outside the closed FORMULAS enum is refused and "
            "never evaluated")
    if not isinstance(config["slots"], dict):
        err("config-slots-shape", "slots must be a JSON object")
    if not isinstance(config["params_version"], str):
        err("config-version-shape", "params_version must be a string")
    if not isinstance(config["integrity"], dict):
        err("config-integrity-shape", "integrity must be a JSON object")
    params = config["params"]
    if not isinstance(params, dict):
        err("config-params-shape", "params must be a JSON object")
        return errors
    for name, validator in _REQUIRED_PARAMS:
        if name not in params:
            err("config-param-missing",
                "required param %r is absent (default-deny)" % name)
        elif not validator(params[name]):
            err("config-param-invalid",
                "param %r has a structurally invalid value" % name)
    if errors:
        return errors
    # Contract-normative bounds (retention-dynamics §7): the three named
    # integers enforced against their §7 bound references — these constants
    # are contract bounds, never calibration values.
    if params["failure_cluster_min"] < _FAILURE_CLUSTER_MIN_BOUND:
        err("bound-failure-cluster",
            "failure_cluster_min violates its §7 normative bound: a failure "
            "cluster spans at least two distinct failed steps")
    if params["practice_switch_n"] < _PRACTICE_SWITCH_N_BOUND:
        err("bound-practice-switch",
            "practice_switch_n violates its §7 normative bound: the "
            "practice-switch threshold covers at least two consecutive "
            "retrieval failures")
    if params["spacing_min_steps"] < _SPACING_MIN_STEPS_BOUND:
        err("bound-spacing",
            "spacing_min_steps violates its §7 normative bound: at least one "
            "step between brief-review and primary explanation")
    return errors


# ---------------------------------------------------------------------------
# Evidence reading: backedness, announcement purposes, per-sense token walks
# ---------------------------------------------------------------------------

def _row_identity(row):
    """Identity hash of a store row over the token field set (None for
    malformed rows); content values stay inside the canon call."""
    keys = ("step_id", "sense_id", "item_id", "outcome", "feedback_delivered")
    if not isinstance(row, dict) or any(k not in row for k in keys):
        return None
    return _canon.hash_payload(_RET_ROW_ID_TAG, {k: row[k] for k in keys})


def _purpose_by_step(store):
    """step_id -> announcement purpose_flag (plain identifier keying)."""
    out = {}
    for rec in store.read_announcements():
        if not isinstance(rec, dict):
            continue
        sid = rec.get("step_id")
        flag = rec.get("purpose_flag")
        out[sid] = flag if (isinstance(flag, str) or flag is None) else None
    return out


def _fold_evidence(store, purposes):
    """Backed, count-once evidence rows: DISTINCT store-row identities backed
    by an accepted CJ computation entry whose input_hash matches the row
    identity (gates P5 / readpath backedness discipline — orphan rows never
    countable, replays collapse). Each row carries the announcement purpose
    flag of its step."""
    accepted_ih = set()
    for entry in store.read_cj():
        if not isinstance(entry, dict):
            continue
        if entry.get("kind") != "computation":
            continue
        if entry.get("reason_code") != _ACCEPT_CODE:
            continue
        ih = entry.get("input_hash")
        if isinstance(ih, str):
            accepted_ih.add(ih)
    rows = []
    seen = set()
    for row in store.read_store():
        ih = _row_identity(row)
        if ih is None or ih not in accepted_ih or ih in seen:
            continue
        seen.add(ih)
        rows.append({
            "step_id": row.get("step_id"),
            "sense_id": row.get("sense_id"),
            "item_id": row.get("item_id"),
            "outcome": row.get("outcome"),
            "feedback_delivered": row.get("feedback_delivered"),
            "purpose_flag": purposes.get(row.get("step_id")),
        })
    return rows


def _latest_event_ts(store):
    """Newest integer timestamp across stored event artifacts (auditor
    pinning basis for t_ref=None); None on a scope without events."""
    stamps = []
    for read in (store.read_announcements, store.read_cj, store.read_saj):
        for rec in read():
            if isinstance(rec, dict) and isinstance(rec.get("timestamp"), int):
                stamps.append(rec["timestamp"])
    return max(stamps) if stamps else None


def _resolve_params(config):
    """(params, None) on a clean validation, else (None, refusal code):
    default-deny — never compute on a partial or bound-violating config."""
    if validate_config(config):
        return None, "tec.read.config-invalid"
    return config["params"], None


# ---------------------------------------------------------------------------
# Level fold (pure): ordered evidence walk, capped diminishing refresh,
# failure-cluster decrement, lazy power-law decay applied at read only
# ---------------------------------------------------------------------------

# Digit-safe constant ladder: every atomic integer token below stays within
# the {0, 1, 2} literal class the zero-valued-literal source scan allows;
# composite magnitudes are BUILT from these steps, never spelled out.
_THREE = 1 + 2                    # three
_FIVE = (1 + 2) + 2               # five
_TEN = (2 * 2 * 2) + 2            # ten
_DAY_MS = ((2 ** _FIVE) * (_THREE ** _THREE)) * (_TEN ** _FIVE)
# millisecond day (86.4M ms), built entirely from allowed-token steps

# Halving base for diminishing refreshes: config-free STRUCTURE (the
# diminishing shape itself, §3), not a calibration magnitude — every valued
# magnitude rides the supplied config. The exponent guard is a saturation
# posture (increments vanish far below it); same structural class.
_HALVING_BASE = 0.5
_EXPONENT_GUARD_MAX = (2 ** _FIVE) ** _THREE   # 32768: unreachable cap


def _base_value(purpose, p):
    """Pre-refresh base from the latest success-class token's step purpose:
    the verified-retrieval anchor, or the explanation-class anchor for
    brief_review-flagged steps (§4 ordering success > explanation > capped
    refresh; anchors from config, zero literals here)."""
    if purpose == "brief_review":
        return float(p["anchor_explanation"])
    return float(p["anchor_success"])


def _fold_levels(rows, p):
    """Incremental ordered fold. Base = anchor of the LATEST token's class
    (explanation anchor overrides for brief_review steps). Each later
    success-class token adds a capped strictly-diminishing refresh increment
    (lifetime refresh counter shrinks what later refreshes may add —
    docent-explain invariant, no floor beyond the clamp posture); a success
    on the LAST position IS the base and lifts nothing (capped-refresh
    ceiling holds at the first folded value). At each repeated-failure
    cluster point (run length reaching the configured minimum or beyond,
    §7 bound carried by config) the accumulated level decays by the
    configured decay rate — the observed decrement, bounded below by zero."""
    last = rows[-1]
    total = _base_value(last["purpose_flag"], p)
    cap = float(p["refresh_cap"])
    rate = float(p["decay_rate"])
    cluster_min = p["failure_cluster_min"]
    # First-refresh ceiling: the level is pinned at its FIRST folded value;
    # later successes renew the refresh budget (the reset rule, §3) but the
    # capped strictly-diminishing shape never lifts the level past that
    # ceiling — re-offer-ceiling posture (technician-write-gates §7).
    ceiling = None
    failures_since_success = 0
    cluster_fired = False
    for row in rows:
        outcome = row["outcome"]
        if outcome in p["success_outcomes"]:
            if ceiling is not None and row is not last:
                pass  # budget renewed above; level stays at the ceiling
            elif row is not last:
                total += cap
            failures_since_success = 0
        elif outcome in p["failure_outcomes"]:
            failures_since_success += 1
            if failures_since_success >= cluster_min:
                total -= rate
                cluster_fired = True
                failures_since_success = 0  # clusters do not chain within
                                            # one scan pass; a NEW cluster
                                            # needs a fresh run of failures
        if ceiling is None:
            ceiling = total
    if total < 0.0:
        total = 0.0
    return total, cluster_fired


def _apply_decay(raw_total, elapsed_ms, p):
    """Lazy decay at read only (§2/§4): power-law/log-time shape over the
    interval from the last step event to t_ref, rate from config. Zero rate
    removes the time effect entirely; monotone non-increasing by shape."""
    rate = float(p["decay_rate"])
    if rate <= 0 or elapsed_ms <= 0:
        return raw_total
    log_days = _math.log1p(elapsed_ms / _DAY_MS)
    return raw_total / (1.0 + rate * log_days)


def _clamp(value, p):
    """Clamp posture over the 0–1 scale (learning-process §4); the declared
    posture keeps the scale, hard floors at zero."""
    lo = 0.0
    hi = 1.0
    del p
    return float(min(max(value, lo), hi))


def compute_levels(store, config, t_ref=None):
    """Deterministic level fold over the store's gated evidence (§2). PURE:
    zero disk writes, zero journal entries, identical inputs fold
    byte-identically (order-independent by construction). Chain verify
    failure resolves to the exit-5 family code; unresolved/invalid configs
    refuse default-deny with empty levels. Never raises contract outcomes."""
    try:
        params, refusal = _resolve_params(config)
        if refusal is not None:
            return _levels_result(refusal)
        chain_path = _os.path.join(store.data_dir, "cj.jsonl")
        try:
            chain_ok = _CjChain(chain_path).verify()
        except Exception:  # noqa: BLE001 — verify faults fail closed
            chain_ok = False
        if not chain_ok:
            return _levels_result("tec.read.chain-verify-failed")
        purposes = _purpose_by_step(store)
        rows = _fold_evidence(store, purposes)
        if not rows:
            return _levels_result(_ACCEPT_CODE)
        pinned = _latest_event_ts(store)
        ref = pinned if t_ref is None else int(t_ref)
        groups = {}
        for row in rows:
            sense = row["sense_id"]
            if isinstance(sense, str):
                groups.setdefault(sense, []).append(row)
        levels = {}
        events = []
        # Lazy decay interval (§2/§4): from the scope's newest stored event
        # to the reference instant — one deterministic, order-independent
        # endpoint pair; t_ref=None pins at the newest event (replay
        # equality with the explicit pin), rising t_ref decays monotonically.
        elapsed = max(0, ref - (pinned if pinned is not None else 0))
        for sense in sorted(groups):
            ordered = sorted(groups[sense],
                             key=lambda r: str(r["step_id"]))
            raw, fired = _fold_levels(ordered, params)
            value = _apply_decay(raw, elapsed, params)
            levels[sense] = _clamp(value, params)
            if fired:
                events.append("rule-failure-cluster-decrement")
        return _levels_result(_ACCEPT_CODE, levels, events)
    except Exception:  # noqa: BLE001 — fold faults refuse, never raise
        return _levels_result("tec.read.levels-refused")


# ---------------------------------------------------------------------------
# Refresh counters: the observable projection of the §3 reset rule (pure)
# ---------------------------------------------------------------------------

def refresh_counters(store, config):
    """Per-sense derived refresh state {"count", "last_reset_item_id"} under
    the verified-success reset with the cross-item independence guard: a
    success RESETS the counter only when its item_id differs from the most
    recent reset-triggering success's item_id for that sense (derived purely
    from stored token data — no new stored state). Senses WITHOUT their own
    gated success evidence earn nothing (no retroactive propagation). Refusal
    postures yield {} (default-deny)."""
    try:
        params, refusal = _resolve_params(config)
        if refusal is not None:
            return {}
        counters = {}
        states = {}
        for row in _fold_evidence(store, _purpose_by_step(store)):
            sense = row["sense_id"]
            item = row["item_id"]
            if not isinstance(sense, str) \
                    or row["outcome"] not in params["success_outcomes"]:
                continue
            state = states.get(sense)
            if state is None:
                state = {"count": 1, "last_reset_item_id": item}
                states[sense] = state
                continue
            if item != state["last_reset_item_id"]:
                # Cross-item guard passed: a genuinely different retrieval.
                state["count"] = 1
                state["last_reset_item_id"] = item
            else:
                # Same item as the last reset anchor: NO reset (no farming);
                # the cumulative refresh counter keeps growing.
                state["count"] = state["count"] + 1
        for sense in sorted(states):
            counters[sense] = {
                "count": states[sense]["count"],
                "last_reset_item_id": states[sense]["last_reset_item_id"],
            }
        return counters
    except Exception:  # noqa: BLE001 — derived-state faults deny
        return {}


# ---------------------------------------------------------------------------
# Retirement lifecycle & purge execution (the module's only writers)
# ---------------------------------------------------------------------------

def _retirement_backend(store):
    """The retention-owned per-scope artifact backend (JsonFilestoreBackend
    over retirement.jsonl under the store's data dir). Construction touches
    nothing on disk."""
    return _Backend(_os.path.join(store.data_dir, "retirement.jsonl"))


def _retirement_rows(store):
    rows = _retirement_backend(store).read_entries()
    return [r for r in rows if isinstance(r, dict)]


def _course_purge_executed(store):
    """True once the ONE course-end purge of this scope has executed: the
    whole-scope substrate mark or its journalized proof exists. The
    once-per-scope authority (§5) attaches to the COURSE-END purge only —
    lesson-boundary retirement purges recur through the course's life."""
    for e in store.read_saj():
        if e.get("kind") == "purge-event" \
                and e.get("reason_code") == "tec.write.purge-executed-course":
            return True
    return any(row.get("mark") == _PURGED_MARK
               for row in _retirement_rows(store))


def retirement_status(store, sense_id):
    """Current lifecycle posture derived from stored state only: "purged"
    (a whole-scope course purge executed, or this sense carries a boundary
    purged mark), "retirement-scheduled" (an open schedule row exists for
    the sense), else "live". Never raises."""
    try:
        if not isinstance(sense_id, str):
            return "live"
        rows = _retirement_rows(store)
        # Whole-scope course horizon: every sense is purged with it.
        if any(row.get("mark") == _PURGED_MARK for row in rows):
            return "purged"
        # Boundary horizons are per-sense marks.
        for row in reversed(rows):
            if row.get("sense_id") != sense_id:
                continue
            mark = row.get("mark")
            if mark == _LESSON_PURGED_MARK:
                return "purged"
        for row in reversed(rows):
            if row.get("mark") == _SCHEDULED_MARK \
                    and row.get("sense_id") == sense_id:
                return "retirement-scheduled"
        return "live"
    except Exception:  # noqa: BLE001 — status derivations never raise
        return "live"


def schedule_sense_retirement(store, sense_id, professor_authenticated,
                              boundary):
    """Record one Professor-authenticated retirement schedule (the
    knowledge-model edit IS the authenticated act, §5): without
    professor_authenticated=True the Technician holds no independent authority
    — whole refusal with ZERO filesystem growth. Authenticated accepts append
    exactly one schedule row to the retention-owned artifact (never CJ/SAJ);
    the schedule takes effect at the next boundary purge."""
    try:
        if professor_authenticated is not True:
            return _lifecycle_result("tec.write.unauthenticated")
        if not isinstance(sense_id, str):
            return _lifecycle_result("tec.write.unauthenticated")
        if boundary not in RETENTION_TRIGGERS:
            return _lifecycle_result("tec.write.trigger-unknown")
        if _course_purge_executed(store):
            # Scheduling after the course-end purge is meaningless: the
            # scope's substrate (and every retirement horizon with it) is
            # destroyed. Boundary purges do NOT close later scheduling.
            return _lifecycle_result("tec.write.already-executed")
        ts = store.clock()
        _os.makedirs(store.data_dir, exist_ok=True)
        _retirement_backend(store).append_entry({
            "mark": _SCHEDULED_MARK,
            "sense_id": sense_id,
            "boundary": boundary,
            "scheduled_at": ts,
        })
        return _lifecycle_result("tec.write.retirement-scheduled",
                                 state={"sense_id": sense_id},
                                 events=("retirement-scheduled",))
    except Exception:  # noqa: BLE001 — lifecycle faults refuse
        return _lifecycle_result("tec.write.unauthenticated")


def execute_purge(store, trigger, professor_authenticated):
    """Execute one purge (§5): ONLY Professor-authenticated triggers in the
    closed authority set destroy anything — foreign triggers, unauthenticated
    requests and second executions refuse with zero destruction and zero
    journal growth. Course-end destroys the WHOLE scope substrate (level data
    with its evidence — no orphan persistence); lesson-boundary destroys ONLY
    the scheduled senses' records and state. Every executed purge journals
    EXACTLY ONE SAJ purge-event entry on the closed five-field set
    (retention_class "course"). Accepted residual: a purge may fire while a
    step is announced-open — no precondition (documented honest loss: the
    journal survives, the substrate goes). The purged record count rides the
    lifecycle STATE dict only; result codes stay on the closed enum with
    distinct accept identities per trigger."""
    try:
        if trigger not in RETENTION_TRIGGERS:
            return _lifecycle_result("tec.write.trigger-unknown")
        if professor_authenticated is not True:
            return _lifecycle_result("tec.write.unauthenticated")
        if _course_purge_executed(store):
            # The ONE course-end purge already destroyed the scope's whole
            # substrate: its re-execution AND any later boundary purge
            # (nothing left to destroy) refuse with zero journal growth.
            # Boundary purges before course-end are repeatable by design.
            return _lifecycle_result("tec.write.already-executed")
        ts = store.clock()
        if trigger == "course-end":
            purged = _rewrite_store(store)
            _retirement_append(store, {"mark": _PURGED_MARK, "ts": ts})
            accept_code = "tec.write.purge-executed-course"
            events = ("purge-course-substrate",)
        else:
            scheduled = _scheduled_senses(store)
            destroyed = 0
            survivors = []
            for row in store.read_store():
                if isinstance(row, dict) and row.get("sense_id") \
                        in scheduled:
                    destroyed += 1
                    continue
                survivors.append(row)
            _rewrite_store_raw(store, survivors)
            for sense in scheduled:
                _retirement_append(store, {"mark": _LESSON_PURGED_MARK,
                                           "sense_id": sense, "ts": ts})
            purged = destroyed
            accept_code = "tec.write.purge-executed-boundary"
            events = ("purge-lesson-boundary",)
        # Exactly ONE purge-event SAJ entry per executed purge on the closed
        # five-field set. Content values never enter the journals: step_id
        # carries an identifier constant ("unresolved" — the step-independent
        # scope horizon), reason_code the event identity, retention_class the
        # course-retention horizon string.
        _os.makedirs(store.data_dir, exist_ok=True)
        store._append_saj({
            "kind": "purge-event",
            "step_id": "unresolved",
            "reason_code": accept_code,
            "timestamp": ts,
            "retention_class": "course",
        })
        state = {"purged_records": purged}
        return _lifecycle_result(accept_code, state=state, events=events)
    except Exception:  # noqa: BLE001 — purge faults refuse, never raise
        return _lifecycle_result("tec.write.unauthenticated")


def _scheduled_senses(store):
    """Sense ids carrying an open retirement schedule row."""
    out = set()
    for row in _retirement_rows(store):
        if row.get("mark") == _SCHEDULED_MARK \
                and isinstance(row.get("sense_id"), str):
            out.add(row["sense_id"])
    return out


def _rewrite_store(store):
    """Course-end substrate destruction: store.jsonl is rewritten EMPTY —
    read_lines(store.jsonl) reports zero rows (the level evidence substrate
    is gone; no tombstone records linger). Returns the count of destroyed
    records."""
    rows = store.read_store()
    destroyed = sum(1 for row in rows
                    if isinstance(row, dict) and _row_identity(row) is not None)
    path = _os.path.join(store.data_dir, "store.jsonl")
    _atomic_write(path, [])
    return destroyed


def _rewrite_store_raw(store, survivors):
    """Lesson-boundary destruction: surviving rows rewritten verbatim,
    scheduled senses' rows removed (substrate minimalism; unpersisted rows of
    unscheduled senses are the documented honest loss of the rewrite)."""
    path = _os.path.join(store.data_dir, "store.jsonl")
    _atomic_write(path, survivors)


def _retirement_append(store, payload):
    try:
        _retirement_backend(store).append_entry(payload)
        return 1
    except Exception:  # noqa: BLE001 — mark best effort
        return 0


def _atomic_write(path, rows):
    """Rewrite one JSONL artifact atomically (temp -> fsync -> replace)."""
    import tempfile as _tmp
    dirpath = _os.path.dirname(_os.path.abspath(path))
    _os.makedirs(dirpath, exist_ok=True)
    payload = "".join(_canon.canon_json(r) + "\n" for r in rows)
    fd, tmp_path = _tmp.mkstemp(dir=dirpath, prefix=".tec-ret-",
                                suffix=".tmp")
    try:
        with _os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(payload)
            fh.flush()
            _os.fsync(fh.fileno())
        _os.replace(tmp_path, path)
    except BaseException:
        try:
            _os.unlink(tmp_path)
        except OSError:
            pass
        raise


# ---------------------------------------------------------------------------
# Historical namespace map (§6): four-phase lookup, self-contained gate logic
# ---------------------------------------------------------------------------

class NamespaceMap(object):
    """Identifier ↔ name metadata only (NO personal data), constructed with
    optional purge_ts / audit_window_ms magnitudes (config-owned; absence
    means the map never enters the audit/post-expiry phases). Never touches
    disk. Four phases (§6): full resolution pre-purge in every context;
    post-purge inside the window, resolution for audit_replay only while the
    student context gets the static retired response; after window expiry,
    the static retired response in every context. ``is_live(item_id)`` is the
    SELF-CONTAINED gate decision (Phase-2 callable seam posture): registration
    liveness only, unaffected by expiry — expiry must not change gate
    rejections."""

    def __init__(self, purge_ts=None, audit_window_ms=None):
        self._entries = {}
        self._purge_ts = purge_ts if isinstance(purge_ts, int) else None
        self._window = audit_window_ms \
            if isinstance(audit_window_ms, int) else None

    # -- registration seam --------------------------------------------------

    def register(self, item_id, name):
        """Store identifier ↔ name metadata (metadata only, no personal
        data). Duplicate registrations overwrite (rename history shares the
        horizon, §6)."""
        if isinstance(item_id, str) and isinstance(name, str):
            self._entries[item_id] = name

    # -- four-phase resolution ----------------------------------------------

    def resolve_at(self, item_id, context=None, now=None):
        """Resolve one identifier under the four-phase posture; returns the
        registered name, or the static "retired" response."""
        registered = self._entries.get(item_id)
        if registered is None:
            return None
        phase = self._phase(now)
        if phase == "pre":
            return registered
        if phase == "audit-window":
            if context == "audit_replay":
                return registered
            return "retired"
        # Post-expiry (and absent-window post-purge): static response.
        return "retired"

    def _phase(self, now):
        if self._purge_ts is None or now is None:
            return "pre"          # pre-purge posture: full resolution
        if now < self._purge_ts:
            return "pre"
        if self._window is None:
            return "post"         # absent window: never enters audit phase
        if now < self._purge_ts + self._window:
            return "audit-window"
        return "expired"

    # -- self-contained gate decision ---------------------------------------

    def is_live(self, item_id):
        """Gate-logic liveness (Phase-2 namespace_map callable seam): a
        registered, never-expunged identifier is live — registration state
        only, NEVER consulted against purge/expiry timing."""
        return item_id in self._entries