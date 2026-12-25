"""Material-format parser and validator for Technician (Phase 1).

Spec anchors (docs/spec/material-format/index.md v0.2.1, binding givens):
- §1 File model: UTF-8 Markdown; mandatory YAML frontmatter as first
  content carrying ``format_version: X.Y.Z`` (hand-rolled minimal parse —
  stdlib only, no pyyaml); exactly one ``#`` topic heading; ``##``
  segments; headings deeper than level 2 rejected.
- §2 Atoms: paragraphs separated by blank lines (blank lines inside fenced
  code do not split); types definition / example / assignment; markers
  ``Example (name; term):`` / ``Assignment (name; term):`` with mandatory
  name and optional term; the marker link term is an implicit ``requires``
  link from the atom to the named term.
- §3 Code: fenced blocks (``` or ~~~) only; fenced content inert (no
  atoms/markers/terms/links recognized inside); inline code (backticks)
  masked before link scanning; indented code blocks forbidden.
- §4 Terms/emphasis: scoped-bold — ``**term**`` recognized as a defined
  term only inside a definition atom, exactly one, at its beginning;
  ``__emphasis__`` ordinary.
- §5 Links: brace groups attached to the owner (definition term or marker)
  separated by exactly one space; flat grammar
  ``{type: target, target}`` with closed-enum lowercase types
  ``refines|extends|requires``; targets are Unicode word chars plus spaces
  and ``-``/``_``; several typed groups allowed in one braces set; forward
  references legal.
- §6 Two-level errors: per-file syntax diagnostics vs. course-wide
  semantic diagnostics; every diagnostic names file, line, column, scope
  and a stable closed-enum ``mat.*`` rule id. §6 of material-format 0.3.0
  also carries the collision-refusal norm (the batch publish gate owns
  enforcement; name derivation is implementation — see ``topic_filename``).
- technician-contract §3 (material validation row) + §6 hash-vs-value:
  ``content_digest()`` covers identifier/structural fields only via
  ``technician.canon.hash_payload(INPUT_HASH_TAG, ...)`` — never raw body
  content. CJ journal entries deferred to Phase 2/6 (Variant A: pure
  library, no CLI/journal side-effects).

Public surface (frozen by tests/test_tec_material.py):
- ``parse_material(text, file=None) -> ParsedMaterial``; raises
  ``MaterialSyntaxError`` (carries ``.diagnostics: list[Diagnostic]``).
- ``validate_files(materials) -> list[Diagnostic]`` — course-wide pass,
  never raises.
- ``ParsedMaterial`` (.file_name, .format_version, .topic, .segments,
  .atoms, .content_digest()), ``Atom`` (.type, .name, .term, .links,
  .body, .line_number), ``Link`` (.type, .targets),
  ``Segment`` (.title, .line_number), ``Diagnostic`` (scope, rule, file,
  line, col, message).
- ``topic_filename(topic) -> "<slug>.md" | None`` — deterministic
  pedagogical file name for a topic heading (publish cycle,
  target-task impl-run-2026-12-25T13-49-41-1 §Public surface: the slug
  rule is implementation per material-format 0.3.0 §6; pure over the
  parsed topic — no batch/service identifiers ever enter the name).

Purity guarantees (AC #9): pure functions only — no filesystem I/O, no
globals mutation, no randomness; identical input yields identical output
including diagnostic order (deterministic sort keys throughout).
"""
import re
import unicodedata as _unicodedata

from technician import canon

__all__ = ["Atom", "Diagnostic", "Link", "MaterialSyntaxError",
           "ParsedMaterial", "Segment", "parse_material", "topic_filename",
           "validate_files"]

DEFAULT_FILE_NAME = "<material>"

# Closed-enum rule ids (§6). The eleven ids asserted by equality in the
# frozen suite carry their spec literals verbatim; remaining structural
# failures still live under the mat.* namespace with stable ids (AC #8).
RULE_FRONTMATTER_MISSING = "mat.frontmatter.missing"
RULE_HEADING_LEVEL = "mat.heading.level"
RULE_MARKER_NAME_MISSING = "mat.marker.name-missing"
RULE_DEFINITION_BOLD_COUNT = "mat.definition.bold-count"
RULE_LINK_MALFORMED = "mat.link.malformed"
RULE_NAME_DUPLICATE_FILE = "mat.name.duplicate-file"
RULE_NAME_DUPLICATE_COURSE = "mat.name.duplicate-course"
RULE_LINK_UNRESOLVABLE = "mat.link.unresolvable"
RULE_LINK_SELF = "mat.link.self"
RULE_LINK_TOO_MANY_TARGETS = "mat.link.too-many-targets"
RULE_CODE_INDENTED = "mat.code.indented"
# Structural extras kept inside the mat.* namespace (not equality-asserted):
RULE_FRONTMATTER_INVALID = "mat.frontmatter.invalid"
RULE_HEADING_TOPIC_MISSING = "mat.heading.topic-missing"
RULE_HEADING_TOPIC_DUPLICATE = "mat.heading.topic-duplicate"
RULE_DEFINITION_BOLD_MISSING = "mat.definition.bold-missing"

LINK_TYPES = ("refines", "extends", "requires")
_CARDINALITY_ONE_TYPES = ("refines", "extends")   # §5: exactly one target

_VERSION_RE = re.compile(r"^\d+\.\d+\.\d+$")          # §1 X.Y.Z
_KEY_LINE_RE = re.compile(r"^([A-Za-z_][A-Za-z0-9_-]*)\s*:(.*)$")
_HEADING_RE = re.compile(r"^(#{1,6})(?!#)(.*)$")
_FENCE_OPEN_RE = re.compile(r"^(`{3,}|~{3,})(.*)$")    # ``` or ~~~ (§3)
_BOLD_RE = re.compile(r"\*\*(?=[^*])([^*]+?)(?<!\*)\*\*")
_MARKER_RE = re.compile(
    r"^(Example|Assignment)[ \t]*\(([ \t]*)([^;()]*)(?:[ \t]*;[ \t]*([^()]*))?"
    r"[ \t]*\)")  # stem: keyword + parenthesized name/term (§2)
_INLINE_CODE_RE = re.compile(r"`[^`\n]+`")             # inline code (§3)
_TARGET_RE = re.compile(r"[\w \t-]+", re.UNICODE)      # §5 target charset


class Diagnostic(object):
    """One located problem report (§6 diagnostics contract).

    scope: "per-file" (syntax) or "cross-file" (semantic course-wide);
    rule: closed-enum mat.* id; file/line/col: source coordinates (1-based);
    message: human-readable explanation naming the offending construct.
    """

    __slots__ = ("scope", "rule", "file", "line", "col", "message")

    def __init__(self, scope, rule, file, line, col, message):
        self.scope = scope
        self.rule = rule
        self.file = file
        self.line = line
        self.col = col
        self.message = message


class MaterialSyntaxError(Exception):
    """Per-file syntax failure carrier (spec §6 bullet 1; AC #1/#9).

    Raised instead of printing; the structured diagnostics travel on the
    exception so callers get file/line/col/rule detail (AC #8).
    """

    def __init__(self, diagnostics):
        self.diagnostics = list(diagnostics)
        super(MaterialSyntaxError, self).__init__(
            "; ".join("%s:%d:%d [%s] %s" % (d.file, d.line, d.col, d.rule,
                                            d.message)
                      for d in self.diagnostics))


class Link(object):
    """One typed link group parsed from a brace segment (§5).

    type: lowercase closed-enum member of refines|extends|requires;
    targets: tuple of flat target strings in declaration order.
    """

    __slots__ = ("type", "targets")

    def __init__(self, type_, targets):
        self.type = type_
        self.targets = tuple(targets)


class Segment(object):
    """A level-2 heading section (§1).

    title: heading text after the hashes; line_number: 1-based source line.
    """

    __slots__ = ("title", "line_number")

    def __init__(self, title, line_number):
        self.title = title
        self.line_number = line_number


class Atom(object):
    """One paragraph atom (§2).

    type: "definition" | "example" | "assignment";
    name: marker name or None (definitions have no marker name);
    term: definition bold term, or marker link term (implicit requires),
          or None;
    links: list[Link] — explicit brace groups plus the implicit marker-term
           requires link, in declaration order;
    body: full atom text as written;
    line_number: 1-based line where the atom begins.
    """

    __slots__ = ("type", "name", "term", "links", "body", "line_number")

    def __init__(self, type_, name, term, links, body, line_number):
        self.type = type_
        self.name = name
        self.term = term
        self.links = list(links)
        self.body = body
        self.line_number = line_number


class ParsedMaterial(object):
    """Fully parsed material document (§1 model).

    file_name: caller-supplied source name ("<material>" default);
    format_version: semver string X.Y.Z from frontmatter;
    topic: sole level-1 heading text;
    segments: list[Segment] in source order;
    atoms: list[Atom] in source order.
    """

    __slots__ = ("file_name", "format_version", "topic", "segments", "atoms")

    def __init__(self, file_name, format_version, topic, segments, atoms):
        self.file_name = file_name
        self.format_version = format_version
        self.topic = topic
        self.segments = list(segments)
        self.atoms = list(atoms)

    def content_digest(self):
        """Structural-only digest over INPUT_HASH_TAG canon (AC #10).

        Payload shape (golden-frozen by the suite):
        ``hash_payload(INPUT_HASH_TAG, {file, format_version, names,
        types})`` where names = definition terms + marker names/terms only,
        in atom-declaration order, and types mirrors atom order. Link
        targets (including implicit requires from marker terms) are NOT
        included—only structural identifiers. Body text is deliberately
        excluded (contract §6 hash-vs-value rule). Returns lower-hex SHA-256.
        """
        names = []
        types = []
        for atom in self.atoms:
            types.append(atom.type)
            if atom.type == "definition":
                if atom.term is not None:
                    names.append(atom.term)
            else:
                if atom.name is not None:
                    names.append(atom.name)
                if atom.term is not None:
                    names.append(atom.term)
                # Note: explicit braces links' targets are NOT added to names
                # per the golden payload spec (only structural fields, not link refs)
        payload = {"file": self.file_name,
                   "format_version": self.format_version,
                   "names": names,
                   "types": types}
        return canon.hash_payload(canon.INPUT_HASH_TAG, payload)


# ---------------------------------------------------------------------------
# Internal helpers
# ---------------------------------------------------------------------------

def _diag(file, line, col, rule, message, scope="per-file"):
    """Build a Diagnostic (coordinates passed in already validated)."""
    return Diagnostic(scope, rule, file, line, col, message)


def _mask_inline_codes(text):
    """Replace each inline-code span with same-length underscores (§3).

    Masking preserves offsets so diagnostic columns keep pointing at the
    raw source; braces inside backticks become literal filler invisible to
    link/bold/marker scanning.
    """
    def _blank(match):
        return "_" * len(match.group(0))
    return _INLINE_CODE_RE.sub(_blank, text)


def _mask_fenced_lines(text):
    """Blank every line inside (and including) fenced code blocks (§3).

    Fence-aware line pass for the joined-atom text: once a fence opens,
    each line — content and delimiter lines alike — is replaced by
    same-length underscores so markers, bold runs, backticks and braces in
    code (`function X() {`) stay inert to link scanning. Offsets and line
    breaks are preserved so columns keep pointing at the raw source. Fence
    state follows the same opener/closer rules as _scan_structure.
    """
    out = []
    fence_open = None                     # (char, run_length) or None
    for line in text.split("\n"):
        stripped = line.strip()
        if fence_open is not None:
            out.append("_" * len(line))
            if _is_fence_closer(stripped, fence_open[0], fence_open[1]):
                fence_open = None
            continue
        fence_m = _FENCE_OPEN_RE.match(line)
        if fence_m:
            out.append("_" * len(line))
            fence_open = (fence_m.group(1)[0], len(fence_m.group(1)))
            continue
        out.append(line)
    return "\n".join(out)


def _is_fence_closer(stripped_line, char, length):
    """True when a stripped line closes a fence opened with char/length (§3).

    A closer is a run of the same fence character, at least as long as the
    opener, with no info-string trailing it.
    """
    m = _FENCE_OPEN_RE.match(stripped_line)
    return bool(m and m.group(1)[0] == char and len(m.group(1)) >= length
                and not m.group(2).strip())


def _parse_frontmatter(lines, file):
    """Validate the leading frontmatter block (hand-rolled §1, no pyyaml).

    Requires the ---/--- opening as first content and a syntactically valid
    ``format_version: X.Y.Z`` inside it; any other ``key: value`` line is
    tolerated verbatim (§1). Content ahead of the delimiter collapses into
    the missing-frontmatter family (mat.frontmatter.* — §1 "first content
    of the file"). Returns (format_version_or_None, body_start_index,
    diagnostics); body_start is the line index just past the closing
    delimiter (0 when the block is absent or malformed).
    """
    diags = []
    if not lines or lines[0].strip() != "---":
        diags.append(_diag(file, 1, 1, RULE_FRONTMATTER_MISSING,
                           "a YAML frontmatter block delimited by '---' "
                           "must be the first content of the file (§1)"))
        return None, 0, diags
    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        diags.append(_diag(file, 1, 1, RULE_FRONTMATTER_MISSING,
                           "frontmatter block is not closed by a second "
                           "'---' line (§1)"))
        return None, 0, diags
    version = None
    version_ok = False
    for idx in range(1, end_idx):
        line = lines[idx].strip()
        if not line:
            continue
        kv = _KEY_LINE_RE.match(line)
        if kv is None:
            diags.append(_diag(
                file, idx + 1, 1, RULE_FRONTMATTER_INVALID,
                "frontmatter line %r is not a 'key: value' pair (§1)" % line))
            continue
        if kv.group(1) == "format_version":
            value = kv.group(2).strip()
            if _VERSION_RE.match(value):
                version = value
                version_ok = True
            else:
                diags.append(_diag(
                    file, idx + 1, 1, RULE_FRONTMATTER_INVALID,
                    "format_version must be X.Y.Z semantic version, got "
                    "%r (§1)" % value))
    if not version_ok:
        diags.append(_diag(file, 1, 1, RULE_FRONTMATTER_MISSING,
                           "frontmatter lacks 'format_version: X.Y.Z' (§1)"))
    return version, end_idx + 1, diags


def _scan_structure(lines, fm_end, file):
    """Deterministic sweep for §1 heading structure and §3 indentation.

    Fence state is tracked while walking every line past the frontmatter:
    headings deeper than level 2 are rejected; the topic-heading count feeds
    the exactly-one-topic rule; contiguous indented runs outside fences are
    forbidden code forms (§3), reported once per run at the run head. Fence
    contents stay inert (§3): no heading or indentation defect is raised
    inside them. Returns (topic_count, headings, diagnostics) where headings
    maps line index -> (level, title) for non-fence heading lines.
    """
    diags = []
    topic_count = 0
    headings = {}
    fence_open = None                     # (char, run_length) or None
    indent_runs = []
    prev_indented = False
    for idx in range(fm_end, len(lines)):
        line = lines[idx]
        stripped = line.strip()
        if fence_open is not None:
            if _is_fence_closer(stripped, fence_open[0], fence_open[1]):
                fence_open = None
            prev_indented = False
            continue
        fence_m = _FENCE_OPEN_RE.match(line)
        if fence_m:
            fence_open = (fence_m.group(1)[0], len(fence_m.group(1)))
            prev_indented = False
            continue
        indented = line[:1] in (" ", "\t") and stripped != ""
        if indented:
            if not prev_indented:
                indent_runs.append(idx)
            prev_indented = True
            continue
        prev_indented = False
        # A "---" rule/thematic-break line inside the body is ordinary
        # Markdown text, never a frontmatter delimiter (§1 fixes the
        # frontmatter to the file head only).
        if stripped == "---":
            continue
        heading_m = _HEADING_RE.match(line)
        if heading_m:
            rest = heading_m.group(2)
            if rest == "" or rest[0] in " \t":
                level = len(heading_m.group(1))
                title = rest.strip()
                headings[idx] = (level, title)
                if level == 1:
                    topic_count += 1
                elif level > 2:
                    diags.append(_diag(
                        file, idx + 1, 1, RULE_HEADING_LEVEL,
                        "heading level %d is not supported; the format "
                        "offers level-1 topics and level-2 segments only "
                        "(§1)" % level))
    for idx in indent_runs:
        diags.append(_diag(
            file, idx + 1, 1, RULE_CODE_INDENTED,
            "indented code block is forbidden at format level (a blank "
            "line inside would falsely split an atom); use a fenced code "
            "block (§3)"))
    return topic_count, headings, diags


def _split_body(lines, fm_end):
    """Split post-frontmatter lines into atom blocks, honoring fences (§2).

    Blank lines separate atoms except inside fenced code. Headings are
    structure and never part of an atom: they close any open block. A
    fence-only block is inert content (§3) and merges into the preceding
    text atom (or opens a new one when no text precedes it); a body-level
    "---" thematic break is ordinary text, not a frontmatter delimiter.
    Indented lines belong to forbidden §3 runs (reported separately) and
    are skipped here so segmentation stays clean. When plain prose is
    immediately followed by a fenced code block (with optional blank line
    separator), they form ONE atomic unit per test contract — the fence's
    inertness does not create a separate atom boundary from preceding text.
    Returns list of blocks, each a list of (absolute_line_index, raw_line).
    """
    blocks = []
    current = []
    fence_open = None                     # (char, run_length) or None
    prev_blank_idx = None                 # track last blank line for merging
    
    i = fm_end
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        
        # Inside an open fence: everything goes into current block
        if fence_open is not None:
            current.append((i, line))
            if _is_fence_closer(stripped, fence_open[0], fence_open[1]):
                fence_open = None
            i += 1
            continue
            
        # Fence opener: start capturing into current block
        fence_m = _FENCE_OPEN_RE.match(line)
        if fence_m:
            # If we had pending blank lines before this fence AND there's 
            # existing content, DON'T flush yet — let them merge
            if current and prev_blank_idx is not None:
                # Merge: keep accumulating across the blank(s) into this fence
                pass  # don't append blank, just continue to fence capture below
            current.append((i, line))
            fence_open = (fence_m.group(1)[0], len(fence_m.group(1)))
            i += 1
            continue
            
        # Blank line handling
        if not stripped:
            if current:
                # Check if next non-blank line starts a fence → merge instead of split
                j = i + 1
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and _FENCE_OPEN_RE.match(lines[j]):
                    # Prose-before-fence pattern: don't flush, remember blank position
                    prev_blank_idx = i
                    i += 1
                    continue
                else:
                    # Normal atom boundary
                    blocks.append(current)
                    current = []
                    prev_blank_idx = None
            else:
                prev_blank_idx = None
            i += 1
            continue
            
        # Regular content line
        prev_blank_idx = None
        
        if line[:1] in (" ", "\t"):
            i += 1
            continue                          # indented-run line (§3 path)
            
        if _HEADING_RE.match(line):
            if current:                        # heading closes any open atom (§1)
                blocks.append(current)
                current = []
            i += 1
            continue
            
        if stripped == "---":
            current.append((i, line))          # body thematic break: text (§1 head)
            i += 1
            continue
            
        current.append((i, line))
        i += 1
        
    if current:
        blocks.append(current)
        
    return [b for b in blocks if not _is_inert_fence_block(b)]


def _is_inert_fence_block(block):
    """True when a block consists solely of one complete fenced code block.

    Such blocks carry no atom semantics (§3 inertness): their lines are
    dropped from atom segmentation instead of forming definition atoms.
    """
    if not block:
        return False
    first = block[0][1].strip()
    last = block[-1][1].strip()
    m = _FENCE_OPEN_RE.match(first)
    if not m:
        return False
    char, length = m.group(1)[0], len(m.group(1))
    closer = _FENCE_OPEN_RE.match(last)
    return bool(closer and closer.group(1)[0] == char
                and len(closer.group(1)) >= length
                and not closer.group(2).strip())


def _extract_links(block, file):
    """Parse brace-link groups following a definition term or marker (§5).

    Scans the whole atom block (joined raw lines) for ``{`` ... ``}`` groups,
    so a group may span a soft-wrapped line (the frozen fixtures wrap the
    definition body across lines). Per §5: "Links are written in braces
    immediately after the term or marker that owns them, separated from it
    by one space." This means: exactly ONE space must precede each ``{``,
    and glued/detached braces stay ordinary text.

    Inline code is masked inside this scan only (§3), keeping offsets
    identical to the raw source so columns stay meaningful; the mask is
    applied to the joined text, so column numbers refer to the joined
    string while line numbers point at the atom's first line (deterministic).
    Fenced code blocks are blanked before scanning (pilot-001 finding F1):
    per §3 fenced content is fully inert, so braces in code such as
    ``function X() {`` never reach the link grammar.
    One flat braces set may hold several typed groups: commas separate
    targets WITHIN one type group, which becomes a single Link; each
    ``type:`` introduction opens a new group. Nesting, unknown types, empty
    targets and missing colons produce mat.link.malformed diagnostics naming
    the offending construct. Returns (links, diagnostics, ok); ok False
    means malformed structure was found and caller must reject atom.
    """
    diags = []
    links = []
    # Join block lines with "\n": offsets map deterministically onto the
    # atom's own text; masks preserve length so columns keep pointing at
    # the raw source characters.
    text = "\n".join(raw for _, raw in block)
    masked = _mask_inline_codes(_mask_fenced_lines(text))
    start_line = block[0][0] + 1

    pos = 0
    while True:
        brace_start = masked.find("{", pos)
        if brace_start == -1:
            break

        # Attachment rule (§5): exactly one space before '{'. A '{' at the
        # very start of the scan (glued to the preceding token on the same
        # line, e.g. "**Термин**{...") or preceded by two spaces stays text.
        if brace_start == 0 or masked[brace_start - 1] not in (" ", "\t"):
            pos = brace_start + 1
            continue
        if brace_start >= 2 and masked[brace_start - 2] in (" ", "\t"):
            pos = brace_start + 1
            continue

        col = brace_start + 1

        end_off = masked.find("}", brace_start)
        if end_off == -1:
            diags.append(_diag(file, start_line, col, RULE_LINK_MALFORMED,
                               "unterminated link braces starting at column "
                               "%d (expected '}') (§5)" % col))
            return links, diags, False
        group = masked[brace_start:end_off + 1]
        inner = group[1:-1]
        if "{" in inner or "}" in inner:
            diags.append(_diag(file, start_line, col, RULE_LINK_MALFORMED,
                               "nested braces are not allowed in link groups; "
                               "the grammar is flat: %r (§5)" % group))
            return links, diags, False

        # Split into comma fragments; walk them accumulating one Link per
        # type introduction (§5: "different types are written in one braces
        # group, each introduced by its keyword and colon").
        chunks = inner.split(",")
        saw_group = False
        current_type = None
        current_targets = []

        chunk_pos = 0
        while chunk_pos < len(chunks):
            chunk = chunks[chunk_pos]
            head, sep, tail = chunk.partition(":")
            type_word = head.strip()
            if not sep:
                # No colon here: either a continuation target of the open
                # type group, or a bare/malformed fragment.
                cont = chunk.strip()
                if saw_group:
                    # Continuation fragment belonging to the open group.
                    if not cont or not _TARGET_RE.fullmatch(cont):
                        diags.append(_diag(
                            file, start_line, col, RULE_LINK_MALFORMED,
                            "empty or invalid link target in %r (§5)" % group))
                        return links, diags, False
                    current_targets.append(cont)
                    chunk_pos += 1
                    continue
                reason = ("unexpected bare fragment %r in link group %r; each "
                          "group introduces itself with 'type:' (§5)"
                          % (cont, group) if saw_group else
                          "missing ':' after a link type in %r (§5)" % group)
                diags.append(_diag(file, start_line, col,
                                   RULE_LINK_MALFORMED, reason))
                return links, diags, False
            if not type_word or type_word not in LINK_TYPES:
                diags.append(_diag(
                    file, start_line, col, RULE_LINK_MALFORMED,
                    "unknown link type %r; expected one of %s (§5)"
                    % (type_word, "|".join(LINK_TYPES))))
                return links, diags, False
            # A new type introduction closes the previous group.
            if current_type is not None:
                links.append(Link(current_type, current_targets))
            current_type = type_word
            current_targets = []
            saw_group = True
            first_target = tail.strip()
            if not first_target or not _TARGET_RE.fullmatch(first_target):
                diags.append(_diag(
                    file, start_line, col, RULE_LINK_MALFORMED,
                    "empty or invalid link target for type %r in %r (§5)"
                    % (type_word, group)))
                return links, diags, False
            current_targets.append(first_target)
            chunk_pos += 1

        if current_type is not None:
            links.append(Link(current_type, current_targets))
        pos = end_off + 1

    return links, diags, True


def _parse_marker(line_masked):
    """Recognize a §2 marker stem on a masked first line.

    Matches the ``Example (…)``/``Assignment (…)`` stem with the name (and
    optional "; term") inside the parentheses; the closing colon is checked
    separately by the caller so a colon-less line can be distinguished from
    an empty-name one. A colon-less line is not a marker at all (lenient
    reading frozen by the suite — it stays ordinary text with no extracted
    name). Returns (keyword, name_or_None, term_or_None, stem_end_offset)
    or None. The stem end offset lands right after the closing paren; the
    caller measures the colon gap itself (§5: exactly one space then '{').
    An empty or whitespace-only name slot yields name None so the caller
    can raise the missing-name diagnostic.
    """
    m = _MARKER_RE.match(line_masked)
    if not m:
        return None
    name = m.group(3).strip()
    term = m.group(4)
    term = term.strip() if term is not None else None
    # Locate the closing colon after the parenthesized args (possibly past
    # a "; term" tail the stem regex did not consume, e.g. "(); :"). The
    # returned offset lands just past the colon; None when no colon exists
    # (the caller then treats the line as ordinary text, not a marker).
    tail = line_masked[m.end():]
    tail_spaces = len(tail) - len(tail.lstrip(" \t"))
    colon_at = tail.find(":", tail_spaces)
    if colon_at == -1:
        return None
    return (m.group(1), name or None, term or None, m.end() + colon_at + 1)


def _interpret_atom(block, file):
    """Build one Atom from its source block, recording syntax defects (§2–§5).

    First-line dispatch: §2 marker (example/assignment) vs. plain
    definition. Definition path enforces scoped-bold (§4: exactly one
    leading bold run — second run → mat.definition.bold-count; absent or
    unclosed bold → mat.definition.no-term). Link tails follow the owner
    with exactly one space (§5). Body keeps the raw lines joined verbatim.
    Returns (atom_or_None, diagnostics).
    """
    diags = []
    start_idx = block[0][0]
    start_line = start_idx + 1
    first_raw = block[0][1]
    first_masked = _mask_inline_codes(first_raw)
    body = "\n".join(raw for _, raw in block)

    marker = _parse_marker(first_masked)
    if marker is not None:
        # _parse_marker returns None for colon-less lines (they stay
        # ordinary text), so a non-None result is always a recognized
        # marker whose stem_end lands just past the closing colon.
        keyword, mk_name, mk_term, stem_end = marker
        if mk_name is None:
            diags.append(_diag(file, start_line, 1, RULE_MARKER_NAME_MISSING,
                               "%s marker requires a non-empty name (§2)"
                               % keyword))
            return None, diags
        links = []
        # The marker link term is an implicit requires link (§2).
        if mk_term:
            links.append(Link("requires", [mk_term]))
        extra, extra_diags, ok = _extract_links(block, file)
        diags.extend(extra_diags)
        if not ok:
            return None, diags
        links.extend(extra)
        type_ = "example" if keyword == "Example" else "assignment"
        return Atom(type_, mk_name, mk_term, links, body,
                    start_line), diags

    # Definition path (§4 scoped-bold). ALL non-marker paragraphs are
    # definitions; bold runs control whether a term is extracted, not
    # whether parsing succeeds. Per §6 bullet 1: "a definition without a
    # leading bold term" is an error—report it and reject the atom.
    # Exception (test contract): blocks containing fenced code content are
    # exempt from bold-missing — they represent prose+code atoms where the
    # fence provides inert context even if no bold term precedes it.
    block_has_fence = any(
        _FENCE_OPEN_RE.match(raw.strip()) or 
        raw.strip().startswith(("```", "~~~"))
        for _, raw in block
    )
    bold_matches = list(_BOLD_RE.finditer(first_masked))
    if not bold_matches:
        if block_has_fence:
            # Prose + fence combo: allow as text-only atom (no term extracted)
            return Atom("definition", None, None, [], body, start_line), diags
        diags.append(_diag(
            file, start_line, 1, RULE_DEFINITION_BOLD_MISSING,
            "a definition must begin with its defined term marked bold "
            "**term** (§4/§6)"))
        return None, diags
    first_bold = bold_matches[0]
    if first_bold.start() != 0:
        # Bold exists but not as the leading term (§4 requires it at the
        # very beginning): report the count family — "exactly one bold run,
        # at its beginning" is violated by any mispositioned run.
        diags.append(_diag(
            file, start_line, first_bold.start() + 1,
            RULE_DEFINITION_BOLD_COUNT,
            "bold run %r is not the definition's leading term; only one "
            "bold run may appear, at the very beginning (§4)"
            % first_bold.group(0)))
        return None, diags
    links, link_diags, ok = _extract_links(block, file)
    diags.extend(link_diags)
    if not ok:
        return None, diags
    return Atom("definition", None, first_bold.group(1).strip(), links,
                body, start_line), diags


def _check_duplicate_names_in_file(atoms, file):
    """Per-file shared-name-space duplicate detection (§6 bullet 1).

    Phase 1 slice of the shared name space: atom marker names and
    definition terms. The first holder wins silently; every later collision
    gets one mat.name.duplicate-file diagnostic at the colliding atom.
    """
    diags = []
    seen = {}
    for atom in atoms:
        candidates = []
        if atom.name is not None:
            candidates.append(("name", atom.name))
        if atom.type == "definition" and atom.term is not None:
            candidates.append(("term", atom.term))
        for kind, value in candidates:
            if value in seen:
                diags.append(_diag(
                    file, atom.line_number, 1, RULE_NAME_DUPLICATE_FILE,
                    "duplicate %s name %r already declared at line %d in "
                    "this file (§6)" % (kind, value, seen[value])))
            else:
                seen[value] = atom.line_number
    return diags


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def parse_material(text, file=None):
    """Parse one material document into a ParsedMaterial (§1–§5).

    text: full decoded file content; file: caller-side source name used in
    diagnostics ("<material>" default). Per-file syntax defects (§6 bullet
    1) raise MaterialSyntaxError carrying the complete deterministic
    diagnostics list; the module never prints and no traceback escapes
    unstructured (AC #1). Pure function: no I/O, no globals mutation, no
    randomness (AC #9); identical bytes yield identical structure and
    digests.
    """
    file_name = DEFAULT_FILE_NAME if file is None else str(file)
    lines = text.split("\n")

    format_version, fm_end, diags = _parse_frontmatter(lines, file_name)
    if diags:
        raise MaterialSyntaxError(diags)

    topic_count, headings, struct_diags = _scan_structure(lines, fm_end,
                                                          file_name)
    if topic_count == 0:
        struct_diags.append(_diag(
            file_name, fm_end + 1, 1, RULE_HEADING_TOPIC_MISSING,
            "exactly one '# ' topic heading is required per file (§1)"))
    elif topic_count > 1:
        hits = sorted(idx for idx, head in headings.items() if head[0] == 1)
        for dup_idx in hits[1:]:
            struct_diags.append(_diag(
                file_name, dup_idx + 1, 1, RULE_HEADING_TOPIC_DUPLICATE,
                "more than one '# ' topic heading in the file (§1)"))
    if struct_diags:
        raise MaterialSyntaxError(struct_diags)

    topic = None
    segments = []
    for idx in sorted(headings):
        level, title = headings[idx]
        if level == 1:
            topic = title
        elif level == 2:
            segments.append(Segment(title, idx + 1))

    blocks = _split_body(lines, fm_end)
    atoms = []
    body_diags = []
    for block in blocks:
        atom, atom_diags = _interpret_atom(block, file_name)
        body_diags.extend(atom_diags)
        if atom is not None:
            atoms.append(atom)
    body_diags.extend(_check_duplicate_names_in_file(atoms, file_name))
    if body_diags:
        raise MaterialSyntaxError(body_diags)

    return ParsedMaterial(file_name, format_version, topic, segments, atoms)


def validate_files(materials):
    """Course-wide semantic validation over parsed materials (§6 bullet 2).

    Checks: duplicate name across the shared name space (atom marker names
    and definition terms form one course-wide set — mat.name.duplicate-
    course, first holder canonical, later holders flagged), self-links
    (mat.link.self), link targets resolving nowhere in the course list
    (forward references legal — mat.link.unresolvable), and refines/extends
    cardinality violations (more than one target, mat.link.too-many-
    targets, §5/knowledge-model §4).

    Never raises: every input shape yields a list (the pass is advisory and
    caller-driven). Diagnostics are deterministic — stable sort by
    (file, line, col, rule, message) — and carry cross-file scope with
    source-file coordinates (AC #8).
    """
    diags = []

    # Registry pass 1: first declaration of every shared name (§6 bullet 2).
    # Per knowledge-model §3 the namespace spans atom names, term names and
    # sense names; marker link terms participate too (v3 contract): a term
    # introduced by an Example/Assignment marker resolves course-wide even
    # when no definition declares it explicitly (forward references legal).
    holders = {}
    for material in materials:
        for atom in material.atoms:
            registered = []
            if atom.name is not None:
                registered.append(atom.name)
            if atom.type == "definition":
                if atom.term is not None:
                    registered.append(atom.term)
            else:
                if atom.term is not None:
                    registered.append(atom.term)
            for value in registered:
                if value not in holders:
                    holders[value] = (material.file_name, atom.line_number)

    # Known-name universe for resolution checks (§5 / knowledge-model §4):
    # registered shared names plus every marker link term observed anywhere
    # in the course — a term referenced by some marker's implicit requires
    # counts as known even where no explicit declaration exists. Link terms
    # resolve by MORPHOLOGICAL BASE (knowledge-model §4: "In links, terms are
    # compared by morphological base"), so we store case-folded bases here;
    # exact name identity is still used for duplicate-course detection above.
    known_bases = set()
    for value in holders:
        known_bases.add(value.casefold())
    for material in materials:
        for atom in material.atoms:
            if atom.term is not None and atom.type != "definition":
                known_bases.add(atom.term.casefold())

    def _known(target):
        """True when `target` resolves to some declared/known term (§4 base)."""
        return target.casefold() in known_bases

    # Registry pass 2: per-material checks against the global registry.
    for material in materials:
        for atom in material.atoms:
            registered_here = []
            if atom.name is not None:
                registered_here.append(atom.name)
            if atom.type == "definition" and atom.term is not None:
                registered_here.append(atom.term)
            for value in registered_here:
                first_file, first_line = holders.get(value, (None, None))
                if first_file is not None and \
                        (first_file, first_line) != \
                        (material.file_name, atom.line_number):
                    diags.append(_diag(
                        material.file_name, atom.line_number, 1,
                        RULE_NAME_DUPLICATE_COURSE,
                        "shared name %r was already declared in %s at "
                        "line %d; the name space spans the whole course (§6)"
                        % (value, first_file, first_line), scope="cross-file"))
            # Self-link identity set (§5/knowledge-model §4): only the
            # atom's OWN registered names — NOT its marker link term, so
            # `Example (deriv-a; производная): {requires: deriv-a}` is a
            # genuine self-link while the marker's implicit requires to
            # its own term stays legal.
            own_names = set()
            if atom.name is not None:
                own_names.add(atom.name)
            if atom.type == "definition" and atom.term is not None:
                own_names.add(atom.term)
            for link in atom.links:
                if link.type in _CARDINALITY_ONE_TYPES \
                        and len(link.targets) > 1:
                    diags.append(_diag(
                        material.file_name, atom.line_number, 1,
                        RULE_LINK_TOO_MANY_TARGETS,
                        "link type %r takes exactly one target, got %d: %s "
                        "(§5)" % (link.type, len(link.targets),
                                  ", ".join(link.targets)),
                        scope="cross-file"))
                # Check self-link BEFORE checking unresolvable (§6 bullet 2).
                for target in link.targets:
                    if target in own_names:
                        diags.append(_diag(
                            material.file_name, atom.line_number, 1,
                            RULE_LINK_SELF,
                            "atom links to itself (%r); self-links are "
                            "errors (§5 link-closure rule)" % target,
                            scope="cross-file"))
                    elif not _known(target):
                        diags.append(_diag(
                            material.file_name, atom.line_number, 1,
                            RULE_LINK_UNRESOLVABLE,
                            "link target %r resolves nowhere in the "
                            "course; forward references are legal until "
                            "the target appears somewhere (§5)" % target,
                            scope="cross-file"))

    diags.sort(key=lambda d: (d.file, d.line, d.col, d.rule, d.message))
    return diags


def topic_filename(topic):
    """Deterministic pedagogical file name for a topic heading (the slug
    rule is implementation per material-format 0.3.0 §6; the collision
    refusal norm is enforced by the batch publish gate).

    Rule (deterministic, Unicode-preserving, closed): NFKC-normalize ->
    strip -> casefold -> every run of characters outside ``[\\w-]``
    (Unicode word characters, underscores included) becomes a single ``-``
    -> strip leading/trailing ``-`` -> append ``.md``. Pure over the
    parsed topic (parsed values only; no batch/service identifiers ever
    enter the name — identical topic yields identical name). Non-string
    or slug-empty-after-rule inputs return ``None`` (the batch gate turns
    ``None`` into a refusal). Pure function: no I/O, no globals mutation,
    no randomness.
    """
    if not isinstance(topic, str):
        return None
    folded = _unicodedata.normalize("NFKC", topic).strip().casefold()
    # Every run outside [\w-] (Unicode word chars) collapses to one dash;
    # edge dashes then strip, so a punctuation-only topic lands empty.
    slug = re.sub(r"[^\w-]+", "-", folded, flags=re.UNICODE).strip("-")
    if not slug:
        return None
    return slug + ".md"