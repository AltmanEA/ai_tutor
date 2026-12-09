"""Canonical JSON serializer and domain-separated hashing for Technician.

Spec anchors:
- ADR Decision 2 (SUBJ-002): SHA-256 over RFC 8785-style canonical JSON,
  domain-separation tags, versioned canon.
- technician-impl-decisions/schemas/canon-v1.json: serialization rules frozen
  byte-for-byte; three domain tags; chain-link construction formula.

Public surface (frozen by tests/test_tec_canon.py):
- canon_json(obj) -> str                canonical text (no trailing newline)
- domain_tag(name) -> str               literal tag, e.g. "tec-cj-entry/v1:"
- hash_payload(tag_text, payload_obj)   sha256 hex over tag || canon_json(payload)
- chain_hash(body, prev_hash_or_None, tag_text=CJ_ENTRY_TAG) -> hex
    * genesis: sha256(tag || canon_json(body))
    * chained: sha256(tag || canon_json({**body, "prev_hash": prev}))
- CJ_ENTRY_TAG / INPUT_HASH_TAG / EVIDENCE_CHECKSUM_TAG / CANON_VERSION
"""
import hashlib
import json

# Canonicalization version bound into the bundle format-version pair
# (canon-v1.json "versioning"; ADR D2 versioning clause).
CANON_VERSION = "1"

# Domain-separation tags — literal strings frozen in canon-v1.json
# "domain_separation_tags". Tag prefixed before canon_json serialization so
# the same body under a different context hashes differently.
CJ_ENTRY_TAG = "tec-cj-entry/v1:"          # CJ chain entries
INPUT_HASH_TAG = "tec-input-hash/v1:"      # input hashes (identifier/structural only)
EVIDENCE_CHECKSUM_TAG = "tec-evidence-checksum/v1:"  # evidence-version checksums


def canon_json(obj):
    """RFC 8785-style canonical JSON text.

    Recursive key sort (alphabetical, case-sensitive), compact separators
    (",", ":"), no whitespace padding, ensure_ascii=True (ASCII-only bytes,
    eliminating encoding ambiguity). Returns a str; its UTF-8 form is pure
    ASCII. No trailing newline.
    """
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True)


def domain_tag(name):
    """Literal domain-separation tag for a registered context name.

    Registered names map to their canon-v1 literals verbatim; an unregistered
    name yields "<name>/v1:" following the same frozen convention.
    """
    registry = {
        "tec-cj-entry": CJ_ENTRY_TAG,
        "tec-input-hash": INPUT_HASH_TAG,
        "tec-evidence-checksum": EVIDENCE_CHECKSUM_TAG,
    }
    if name in registry:
        return registry[name]
    return name + "/v1:"


def hash_payload(tag_text, payload_obj):
    """SHA-256 hex digest over tag || canon_json(payload_obj).

    Domain separation: identical bodies under different tags produce
    unrelated digests, closing the cross-context substitution vector.
    """
    tagged = tag_text + canon_json(payload_obj)
    return hashlib.sha256(tagged.encode("utf-8")).hexdigest()


def chain_hash(body, prev_hash_or_None, tag_text=CJ_ENTRY_TAG):
    """Chain-link digest per canon-v1 construction formula.

        entry[i].hash = SHA256(tag || canon_json(body_i || entry[i-1].hash))

    Genesis (prev_hash None): the body binds alone under the tag.
    Chained: the previous digest folds into the hashed body as "prev_hash"
    (the body already carries it on replay paths — idempotent merge).
    """
    if prev_hash_or_None is None:
        return hash_payload(tag_text, body)
    merged = dict(body)
    merged["prev_hash"] = prev_hash_or_None
    return hash_payload(tag_text, merged)