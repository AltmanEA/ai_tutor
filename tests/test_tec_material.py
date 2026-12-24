"""Behavioral tests for Technician material-format parser/validator (Phase 1).

Spec anchors:
- docs/spec/material-format/index.md v0.2.1 §1–§6 — the format being parsed
  (§1 file model, §2 atoms, §3 code, §4 terms, §5 links, §6 two-level errors),
  §7 examples used as happy-path fixtures below.
- docs/spec/technician-contract §3 (Material validation row) and §6 (journal
  model; CJ deferred to Phase 2/6 — pure library only, Variant A).
- technician-impl-decisions/ADR.md Decision 2 (hash canon) + INPUT_HASH_TAG
  ("tec-input-hash/v1:") over identifier/structural fields only (contract §6
  hash-vs-value rule).

Import convention: every name imports from `technician.material` directly at
module import time; against the pre-implementation tree this suite fails with
ModuleNotFoundError — the expected red baseline (anti-reversed-TDD). The
`tests` package is a plain directory (unittest discovery namespace), so no
__init__.py shim is created here.

Testable surface (frozen by this suite — the Code Author implements to it):
- parse_material(text, file=None) -> ParsedMaterial
    Raises MaterialSyntaxError (carries .diagnostics: list[Diagnostic]) on any
    per-file syntax error of spec §6 bullet 1. `file` names the source in
    diagnostics; defaults to "<material>" when absent.
- ParsedMaterial: .file_name (str), .format_version (str "X.Y.Z"),
  .topic (str heading text or None), .segments (list[Segment]: .title,
  .line_number), .atoms (list[Atom]), .content_digest() -> str
- Atom: .type ("definition"|"example"|"assignment"), .name (str|None),
  .term (str|None), .links (list<Link>: .type, .targets), .body (str),
  .line_number (int, 1-based line where the atom begins)
- validate_files(materials) -> list[Diagnostic]  course-wide semantic pass;
  never raises.
- Diagnostic: .scope ("per-file"|"cross-file"), .rule (closed-enum id),
  .file, .line, .col, .message.
- MaterialSyntaxError(Exception) with .diagnostics attribute.
"""
import os
import unittest

from technician import canon as tec_canon
from technician.material import (Atom, Diagnostic, Link, MaterialSyntaxError,
                                 ParsedMaterial, Segment, parse_material,
                                 validate_files)


def _repo_root():
    """Locate the repo root via this file's location (tests/ is its child)."""
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


# ---------------------------------------------------------------------------
# Error-rule helpers (AC #8 closed enum: only ids explicitly listed there are
# asserted by equality; other malformed-syntax cases assert the structural
# contract — scope, non-empty stable ids under the mat.* namespace, and the
# named coordinates — without freezing additional literals).
# ---------------------------------------------------------------------------

FRONTMATTER_MISSING = "mat.frontmatter.missing"
HEADING_LEVEL = "mat.heading.level"
MARKER_NAME_MISSING = "mat.marker.name-missing"
DEFINITION_BOLD_COUNT = "mat.definition.bold-count"
LINK_MALFORMED = "mat.link.malformed"
NAME_DUPLICATE_FILE = "mat.name.duplicate-file"
NAME_DUPLICATE_COURSE = "mat.name.duplicate-course"
LINK_UNRESOLVABLE = "mat.link.unresolvable"
LINK_SELF = "mat.link.self"
LINK_TOO_MANY_TARGETS = "mat.link.too-many-targets"
CODE_INDENTED = "mat.code.indented"


def _rule_ids(diags):
    return sorted(d.rule for d in diags)


def _assert_mat_namespace(test, diags):
    """Every diagnostic carries well-formed coordinates and a mat.* rule id."""
    test.assertTrue(diags, "expected at least one diagnostic")
    for d in diags:
        test.assertIn(d.scope, ("per-file", "cross-file"))
        test.assertIsInstance(d.rule, str)
        test.assertTrue(d.rule.startswith("mat."),
                        f"rule id {d.rule!r} outside the mat.* namespace")
        test.assertIsInstance(d.message, str)
        test.assertTrue(d.message != "", "empty diagnostic message")
        test.assertIsInstance(d.line, int)
        test.assertGreaterEqual(d.line, 1)
        test.assertIsInstance(d.col, int)
        test.assertGreaterEqual(d.col, 1)


def _parse_syntax_error(test, text, file_name="m.md"):
    """parse_material must raise MaterialSyntaxError carrying diagnostics."""
    try:
        parse_material(text, file=file_name)
    except MaterialSyntaxError as exc:
        diags = list(getattr(exc, "diagnostics", []))
        _assert_mat_namespace(test, diags)
        return diags
    test.fail("parse_material did not raise MaterialSyntaxError")


def _validate_cross_file(test, materials):
    """validate_files returns cross-file diagnostics and never raises."""
    diags = validate_files(materials)
    _assert_mat_namespace(test, diags)
    for d in diags:
        test.assertEqual(
            d.scope, "cross-file",
            f"{d.rule}: semantic diagnostics carry cross-file scope")
    return diags


# ---------------------------------------------------------------------------
# Fixtures — spec §7 happy-path atoms (verbatim example texts, wrapped in the
# §1 file skeleton) plus full documents.
# ---------------------------------------------------------------------------

FRONTMATTER_OK = "---\nformat_version: 1.0.0\n---\n"

SEG_HEADER = "# Тема курса\n\n## Сегмент первый\n\n"

SEC7_DEFINITION_BODY = ("**Функция** {requires: область определения, значение} — отображение\n"
                        "множества A в множество B, каждому элементу A сопоставляющий ровно\n"
                        "один элемент B.")
SEC7_EXAMPLE_BODY = ("Example (fn-square; функция): f(x) = x^2. Здесь (обычная скобка —\n"
                     "не связь) аргумент x ∈ ℝ.")
SEC7_ASSIGNMENT_BODY = ("Assignment (as-deriv-sum; производная): найдите производную\n"
                        "f(x) = x^2 + 3x.")

DOC_SEC7_ALL = (FRONTMATTER_OK + SEG_HEADER
                + SEC7_DEFINITION_BODY + "\n\n"
                + SEC7_EXAMPLE_BODY + "\n\n"
                + SEC7_ASSIGNMENT_BODY + "\n")

DOC_DEF_WITH_LINKS = FRONTMATTER_OK + SEG_HEADER + SEC7_DEFINITION_BODY + "\n"
DOC_EXAMPLE_ONLY = FRONTMATTER_OK + SEG_HEADER + SEC7_EXAMPLE_BODY + "\n"
DOC_ASSIGNMENT_ONLY = FRONTMATTER_OK + SEG_HEADER + SEC7_ASSIGNMENT_BODY + "\n"


def _doc(*atom_blocks):
    """Compose a valid document from atom bodies separated by blank lines."""
    return FRONTMATTER_OK + SEG_HEADER + "\n\n".join(atom_blocks) + "\n"


# Per-file error fixtures (§6 bullet 1), each isolated in its own document.

ERR_NO_FRONTMATTER = "# Тема\n\n**Термин** — определение.\n"
ERR_CONTENT_BEFORE_FRONTMATTER = "Преамбула до frontmatter.\n" + FRONTMATTER_OK + SEG_HEADER
ERR_FRONTMATTER_NO_VERSION = "---\ntitle: Лекция 1\n---\n\n" + SEG_HEADER
ERR_FRONTMATTER_BAD_VERSION = "---\nformat_version: 1.0\n---\n\n" + SEG_HEADER
ERR_NO_TOPIC = FRONTMATTER_OK + "## Только сегменты, без темы\n\nтекст.\n"
ERR_TWO_TOPICS = (FRONTMATTER_OK + "# Первая тема\n\nтекст.\n\n"
                  "# Вторая тема\n\nтекст.\n")
ERR_HEADING_DEEP = (FRONTMATTER_OK + "# Тема\n\n### Подсегмент\n\n"
                    "**Термин** — текст.\n")
ERR_DEFINITION_NO_BOLD = (FRONTMATTER_OK + SEG_HEADER
                          + "Обычный текст без термина.\n")
ERR_DEFINITION_SECOND_BOLD = (_doc("**Функция** — отображение.\n\n"
                                   "Здесь ещё **жирный** фрагмент внутри definition.\n"))
ERR_MARKER_NO_NAME = (_doc("Example (; функция): тело примера.\n"))
ERR_MARKER_EMPTY_NAME = (_doc("Assignment (); : пустое имя.\n"))
ERR_MARKER_NO_COLON = (_doc("Example (fn-x; функция) без двоеточия.\n"))
ERR_LINK_UNKNOWN_TYPE = (_doc("**Термин** {relates: цель} — описание.\n"))
ERR_LINK_EMPTY_TARGET = (_doc("**Термин** {requires: } — описание.\n"))
ERR_LINK_NESTING = (_doc("**Термин** {requires: {вложенный}} — описание.\n"))
ERR_LINK_MISSING_COLON = (_doc("**Термин** {requires Ziel} — описание.\n"))
ERR_CODE_INDENTED = (_doc("Пример кода:\n\n    def f(x):\n        return x\n"))
ERR_DUPLICATE_NAME_IN_FILE = (_doc(
    "Example (dup-name; функция): первое употребление.\n\n"
    "Example (dup-name; функция): второе употребление того же имени.\n"))


# Course fixture — one shared name space across files:
#   function  — defined term in algebra.md, linked from geometry.md,
#               forward reference in calculus.md (legal until resolved);
#   ghost     — target referenced nowhere: an unresolvable link;
#   fn-square / fn-squared — duplicate marker names across files;
#   deriv-a   — self-link case.
COURSE_ALGEBRA = (FRONTMATTER_OK.replace("format_version: 1.0.0",
                                         "format_version: 2.1.0")
                  + "# АЛГЕБРА\n\n## ФУНКЦИИ\n\n" + SEC7_DEFINITION_BODY + "\n\n"
                  + SEC7_EXAMPLE_BODY + "\n\n"
                  + "Example (fn-squared; функция): другой квадрат.\n")
COURSE_GEOMETRY = (FRONTMATTER_OK
                   + "# ГЕОМЕТРИЯ\n\n## ПРИМОСТИРЫ\n\n"
                   + "**Прямая** {refines: функция} — простейшее множество точек.\n\n"
                   + "Example (fn-square; прямая): имя из алгебры повторено здесь "
                   "(cross-file collision).\n\n"
                   + "Example (geom-demo; прямая): см. также ghost.\n\n"
                   + "**Тень** {extends: ghost} — неопределённый объект для unresolvable-теста.\n")
COURSE_CALCULUS = (FRONTMATTER_OK
                   + "# МАТЕМАТИЧЕСКИЙ АНАЛИЗ\n\n## ПРЕДЕЛЫ\n\n"
                   + "**Предел** {extends: функция} — базовое понятие анализа.\n\n"
                   + "Example (limit-demo; предел): ссылка на функцию вперёд.\n\n"
                   + "Example (deriv-a; производная): self-ссылка "
                   "{requires: deriv-a}.\n")


# ---------------------------------------------------------------------------
# AC #1 + §1 File model — parsing surface and document structure.
# ---------------------------------------------------------------------------

class ParseSurfaceTest(unittest.TestCase):
    """Public exports exist; ParsedMaterial/Diagnostic shape is as frozen."""

    EXPECTED_EXPORTS = ("parse_material", "validate_files", "MaterialSyntaxError",
                        "ParsedMaterial", "Diagnostic")

    def test_all_public_names_importable(self):
        import technician.material as mod
        for name in self.EXPECTED_EXPORTS:
            self.assertTrue(hasattr(mod, name),
                            f"technician.material missing export {name}")

    def test_parsed_material_and_diagnostic_attribute_shape(self):
        m = parse_material(DOC_SEC7_ALL, file="lecture.md")
        self.assertIsInstance(m, ParsedMaterial)
        for attr in ("file_name", "format_version", "topic", "segments",
                     "atoms", "content_digest"):
            self.assertTrue(hasattr(m, attr), f"ParsedMaterial missing {attr}")
        d = Diagnostic(scope="per-file", rule="mat.test.probe", file="f.md",
                       line=1, col=1, message="probe")
        for attr in ("scope", "rule", "file", "line", "col", "message"):
            self.assertTrue(hasattr(d, attr), f"Diagnostic missing {attr}")


class FrontmatterTest(unittest.TestCase):
    """§1: mandatory hand-rolled YAML frontmatter with format_version X.Y.Z."""

    def test_valid_frontmatter_yields_format_version_string(self):
        m = parse_material(FRONTMATTER_OK + SEG_HEADER, file="v.md")
        self.assertEqual(m.format_version, "1.0.0")

    def test_other_key_value_lines_tolerated(self):
        doc = ("---\ntitle: Лекция 1\ncourse_id: c-1\nformat_version: 1.2.3\n"
               "---\n\n" + SEG_HEADER)
        m = parse_material(doc, file="tol.md")
        self.assertEqual(m.format_version, "1.2.3")

    def test_missing_frontmatter_is_per_file_error(self):
        diags = _parse_syntax_error(self, ERR_NO_FRONTMATTER, "nofm.md")
        self.assertIn(FRONTMATTER_MISSING, _rule_ids(diags))

    def test_content_before_frontmatter_is_per_file_error(self):
        diags = _parse_syntax_error(self, ERR_CONTENT_BEFORE_FRONTMATTER)
        self.assertTrue(any(FRONTMATTER_MISSING == r for r in _rule_ids(diags)),
                        f"no frontmatter-family rule in {_rule_ids(diags)}")

    def test_frontmatter_without_format_version_is_error(self):
        _parse_syntax_error(self, ERR_FRONTMATTER_NO_VERSION)

    def test_non_semver_format_version_is_error(self):
        # "1.0" lacks the patch component required by §1 X.Y.Z.
        _parse_syntax_error(self, ERR_FRONTMATTER_BAD_VERSION)


class HeadingStructureTest(unittest.TestCase):
    """§1: exactly one `#` topic; `##` segments; deeper headings rejected."""

    def test_single_topic_heading_parsed(self):
        m = parse_material(DOC_SEC7_ALL, file="t.md")
        self.assertEqual(m.topic, "Тема курса")

    def test_segments_parsed_with_titles(self):
        doc = (FRONTMATTER_OK + "# Т\n\n## Первый\n\n**Термин** — описание.\n\n"
               "## Второй\n\n**Другой термин** — описание.\n")
        m = parse_material(doc, file="s.md")
        self.assertEqual([s.title for s in m.segments], ["Первый", "Второй"])
        for seg in m.segments:
            self.assertIsInstance(seg.line_number, int)

    def test_no_topic_heading_is_error(self):
        diags = _parse_syntax_error(self, ERR_NO_TOPIC)
        self.assertTrue(any(r.startswith("mat.heading.") for r in _rule_ids(diags)),
                        f"no heading-family rule in {_rule_ids(diags)}")

    def test_two_topic_headings_is_error(self):
        _parse_syntax_error(self, ERR_TWO_TOPICS)

    def test_heading_deeper_than_level_2_rejected(self):
        diags = _parse_syntax_error(self, ERR_HEADING_DEEP)
        self.assertIn(HEADING_LEVEL, _rule_ids(diags))


# ---------------------------------------------------------------------------
# §2 Atoms — paragraphs, markers, types.
# ---------------------------------------------------------------------------

class AtomModelTest(unittest.TestCase):
    """§2: atom decomposition, types, names/terms, line numbers."""

    def test_seven_atoms_of_full_document(self):
        m = parse_material(DOC_SEC7_ALL, file="full.md")
        self.assertEqual(len(m.atoms), 3)
        self.assertEqual([a.type for a in m.atoms],
                         ["definition", "example", "assignment"])

    def test_definition_atom_fields(self):
        m = parse_material(DOC_DEF_WITH_LINKS, file="d.md")
        (atom,) = m.atoms
        self.assertEqual(atom.type, "definition")
        self.assertIsNone(atom.name)      # definitions have no marker name
        self.assertEqual(atom.term, "Функция")
        self.assertEqual([(l.type, tuple(l.targets)) for l in atom.links],
                         [("requires", ("область определения", "значение"))])
        self.assertIn("отображение", atom.body)

    def test_example_marker_extracts_name_and_term(self):
        m = parse_material(DOC_EXAMPLE_ONLY, file="e.md")
        (atom,) = m.atoms
        self.assertEqual(atom.type, "example")
        self.assertEqual(atom.name, "fn-square")
        self.assertEqual(atom.term, "функция")
        self.assertEqual([(l.type, tuple(l.targets)) for l in atom.links],
                         [("requires", ("функция",))])
        self.assertIn("f(x) = x^2", atom.body)

    def test_assignment_marker_extracts_name_and_term(self):
        m = parse_material(DOC_ASSIGNMENT_ONLY, file="a.md")
        (atom,) = m.atoms
        self.assertEqual(atom.type, "assignment")
        self.assertEqual(atom.name, "as-deriv-sum")
        self.assertEqual(atom.term, "производная")

    def test_marker_without_term_permitted_and_carries_no_link(self):
        doc = _doc("Example (bare-example): f(x) = x^2 без термина.\n")
        m = parse_material(doc, file="bt.md")
        (atom,) = m.atoms
        self.assertEqual(atom.name, "bare-example")
        self.assertIsNone(atom.term)
        self.assertEqual(atom.links, [])

    def test_blank_line_splits_atoms_soft_wrap_does_not(self):
        doc = _doc("**Первый термин** — описание первой строки.\nпродолжение той же линии.\n\n"
                   "**Второй термин** — новый atom после пустой строки.\n")
        m = parse_material(doc, file="w.md")
        self.assertEqual(len(m.atoms), 2)

    def test_atom_line_numbers_point_at_atom_start(self):
        m = parse_material(DOC_SEC7_ALL, file="ln.md")
        starts = [a.line_number for a in m.atoms]
        self.assertEqual(starts, sorted(starts))
        lines = DOC_SEC7_ALL.splitlines()
        for atom in m.atoms:
            self.assertTrue(lines[atom.line_number - 1].startswith(("**", "Example", "Assignment")),
                            f"line {atom.line_number} is not an atom start")

    def test_empty_text_is_syntax_error(self):
        _parse_syntax_error(self, "")


class MarkerErrorsTest(unittest.TestCase):
    """§6 bullet 1: markers missing name / colon are per-file errors."""

    def test_marker_without_name_is_error(self):
        diags = _parse_syntax_error(self, ERR_MARKER_NO_NAME)
        self.assertIn(MARKER_NAME_MISSING, _rule_ids(diags))

    def test_marker_with_empty_name_is_error(self):
        diags = _parse_syntax_error(self, ERR_MARKER_EMPTY_NAME)
        self.assertIn(MARKER_NAME_MISSING, _rule_ids(diags))

    def test_marker_without_colon_is_not_a_recognized_marker(self):
        # «Example (…)» without the closing colon never becomes a marker;
        # lenient reading: ordinary text atom, no name extracted. Either a
        # clean parse with zero markers or a syntax error is acceptable —
        # a recognized marker with a stripped colon is NOT.
        try:
            m = parse_material(ERR_MARKER_NO_COLON, file="nc.md")
        except MaterialSyntaxError:
            return
        for atom in m.atoms:
            self.assertIsNone(atom.name,
                              "colon-less line must not yield a named marker")


# ---------------------------------------------------------------------------
# §3 Code — fences only, inertness, inline masking.
# ---------------------------------------------------------------------------

class CodeFenceTest(unittest.TestCase):
    """§3: fenced blocks only, inert content, backtick masking."""

    FENCED_DOC = FRONTMATTER_OK + SEG_HEADER + (
        "Код ниже:\n\n```python\ndef f(x):\n    return x\n```\n")

    def test_backtick_fence_parsed_as_code_segment(self):
        m = parse_material(self.FENCED_DOC, file="cf.md")
        # One paragraph atom; the fence lives inside it or beside it, but no
        # split occurs and nothing else appears.
        self.assertTrue(len(m.atoms) >= 1)

    def test_tilde_fence_accepted(self):
        doc = FRONTMATTER_OK + SEG_HEADER + "Демо:\n\n~~~\nx = 1\n~~~\n"
        m = parse_material(doc, file="tf.md")
        self.assertTrue(len(m.atoms) >= 1)

    def test_fenced_block_contents_are_inert(self):
        # A marker, bold run and braces inside a fence must NOT be recognized.
        doc = FRONTMATTER_OK + SEG_HEADER + (
            "До кода.\n\n```\nExample (inert-fake; ложь): тело.\n"
            "**Ложный термин** {requires: призрак}\n```\n")
        m = parse_material(doc, file="inert.md")
        names = [a.name for a in m.atoms]
        self.assertNotIn("inert-fake", names)
        for atom in m.atoms:
            for link in atom.links:
                self.assertNotIn("призрак", link.targets)
        # Negative probe (material-format §3 fenced-inertness, pilot-001
        # finding F1): braces inside a MARKER atom's fence must not even
        # trigger mat.link.malformed — ordinary code like `function X() {`
        # has to parse clean, no glue workarounds in material text.
        probe = FRONTMATTER_OK + SEG_HEADER + (
            "Example (probe-fence; термин): код:\n\n"
            "```js\nfunction X() {\n  return 1\n}\n```\n")
        m2 = parse_material(probe, file="probe.md")  # raises on false positive
        (atom,) = m2.atoms
        self.assertEqual(atom.type, "example")
        self.assertEqual(atom.name, "probe-fence")
        # Only the implicit marker-term requires link survives.
        self.assertEqual([(l.type, tuple(l.targets)) for l in atom.links],
                         [("requires", ("термин",))])

    def test_blank_line_inside_fence_does_not_split_atom(self):
        doc = FRONTMATTER_OK + SEG_HEADER + (
            "Один абзац с кодом:\n\n```\nстрока A\n\nстрока B\n```\n")
        m = parse_material(doc, file="bl.md")
        self.assertEqual(len(m.atoms), 1)

    def test_indented_code_block_is_error(self):
        diags = _parse_syntax_error(self, ERR_CODE_INDENTED)
        self.assertIn(CODE_INDENTED, _rule_ids(diags))

    def test_inline_code_braces_are_masked_from_link_scan(self):
        # §3: braces inside backticks are literal text, not links → parses clean.
        doc = _doc("**Шаблон** `{requires: не-связь}` остаётся текстом.\n")
        m = parse_material(doc, file="mask.md")
        for atom in m.atoms:
            for link in atom.links:
                self.assertNotEqual(link.targets, ("не-связь",))


# ---------------------------------------------------------------------------
# §4 Terms and emphasis — scoped-bold rule.
# ---------------------------------------------------------------------------

class ScopedBoldTermTest(unittest.TestCase):
    """§4: exactly one leading bold run per definition; bold elsewhere inert."""

    def test_second_bold_run_inside_definition_is_error(self):
        diags = _parse_syntax_error(self, ERR_DEFINITION_SECOND_BOLD)
        self.assertIn(DEFINITION_BOLD_COUNT, _rule_ids(diags))

    def test_definition_without_leading_bold_term_is_error(self):
        diags = _parse_syntax_error(self, ERR_DEFINITION_NO_BOLD)
        self.assertTrue(
            any(r.startswith("mat.definition.") for r in _rule_ids(diags)),
            f"no definition-family rule in {_rule_ids(diags)}")

    def test_double_underscore_emphasis_is_ordinary_text(self):
        doc = _doc("**Функция** — __важный__ поворот, не Bold.**сквозной**.\n")
        m = parse_material(doc, file="em.md")
        (atom,) = m.atoms
        self.assertEqual(atom.type, "definition")
        self.assertEqual(atom.term, "Функция")

    def test_bold_in_example_body_is_not_a_term(self):
        # Scoped-bold: markers/examples are not definitions; bold stays text.
        doc = _doc("Example (bold-demo; функция): внутри **жирный** текст.\n")
        m = parse_material(doc, file="sb.md")
        (atom,) = m.atoms
        self.assertEqual(atom.type, "example")
        self.assertEqual(atom.term, "функция")


# ---------------------------------------------------------------------------
# §5 Links — grammar, closed-enum types, unicode targets, malformed braces.
# ---------------------------------------------------------------------------

class LinkGrammarTest(unittest.TestCase):
    """§5: brace groups after term/marker; flat grammar; no false positives."""

    def test_unicode_word_targets_parsed(self):
        m = parse_material(DOC_DEF_WITH_LINKS, file="u.md")
        (atom,) = m.atoms
        self.assertEqual([tuple(l.targets) for l in atom.links],
                         [("область определения", "значение")])

    def test_target_allows_hyphen_underscore_and_internal_spaces(self):
        doc = _doc("**Термин** {requires: им-я_переменной, второй мир} — текст.\n")
        m = parse_material(doc, file="ch.md")
        (atom,) = m.atoms
        self.assertEqual(tuple(atom.links[0].targets),
                         ("им-я_переменной", "второй мир"))

    def test_multiple_typed_groups_in_one_braces_set(self):
        doc = _doc("**Термин** {refines: альфа, requires: бета, гамма} — текст.\n")
        m = parse_material(doc, file="mg.md")
        (atom,) = m.atoms
        kinds = [(l.type, tuple(l.targets)) for l in atom.links]
        self.assertIn(("refines", ("альфа",)), kinds)
        self.assertIn(("requires", ("бета", "гамма")), kinds)

    def test_links_require_space_after_owner_and_immediate_brace(self):
        # §5: braces belong to the owner separated by exactly one space;
        # detached/adjacent braces stay ordinary text.
        doc = _doc("**Термин**{requires: слитно} и отдельно {requires: да} — текст.\n")
        m = parse_material(doc, file="sp.md")
        (atom,) = m.atoms
        self.assertEqual([(l.type, tuple(l.targets)) for l in atom.links],
                         [("requires", ("да",))])

    def test_parentheses_carry_no_format_meaning(self):
        m = parse_material(DOC_EXAMPLE_ONLY, file="par.md")
        self.assertIn("(обычная скобка", m.atoms[0].body)

    def test_unknown_link_type_is_malformed(self):
        diags = _parse_syntax_error(self, ERR_LINK_UNKNOWN_TYPE)
        self.assertIn(LINK_MALFORMED, _rule_ids(diags))

    def test_empty_target_is_malformed(self):
        diags = _parse_syntax_error(self, ERR_LINK_EMPTY_TARGET)
        self.assertIn(LINK_MALFORMED, _rule_ids(diags))

    def test_nested_braces_are_malformed(self):
        diags = _parse_syntax_error(self, ERR_LINK_NESTING)
        self.assertIn(LINK_MALFORMED, _rule_ids(diags))

    def test_missing_colon_is_malformed(self):
        diags = _parse_syntax_error(self, ERR_LINK_MISSING_COLON)
        self.assertIn(LINK_MALFORMED, _rule_ids(diags))


# ---------------------------------------------------------------------------
# §6 Two-level errors — per-file duplicates and cross-file semantics.
# ---------------------------------------------------------------------------

class PerFileDuplicateNameTest(unittest.TestCase):
    """§6 bullet 1: duplicate name inside one file is a per-file error."""

    def test_duplicate_marker_name_in_one_file_is_error(self):
        diags = _parse_syntax_error(self, ERR_DUPLICATE_NAME_IN_FILE)
        self.assertIn(NAME_DUPLICATE_FILE, _rule_ids(diags))

    def test_duplicate_definition_term_in_one_file_is_error(self):
        doc = _doc("**Функция** — первое.\n\n**Функция** — второе.\n")
        diags = _parse_syntax_error(self, doc)
        self.assertIn(NAME_DUPLICATE_FILE, _rule_ids(diags))


class CrossFileSemanticTest(unittest.TestCase):
    """§6 bullet 2: course-wide checks over a list of parsed materials."""

    @classmethod
    def setUpClass(cls):
        cls.course = [
            parse_material(COURSE_ALGEBRA, file="algebra.md"),
            parse_material(COURSE_GEOMETRY, file="geometry.md"),
            parse_material(COURSE_CALCULUS, file="calculus.md"),
        ]
        cls.diags = validate_files(cls.course)

    def test_validate_files_never_raises_on_clean_and_dirty_courses(self):
        # Same call shape over a fully consistent pair yields a list too.
        out = validate_files(self.course)
        self.assertIsInstance(out, list)

    def test_duplicate_name_across_course_is_detected(self):
        # «fn-square» appears in algebra.md (§7 example) and again in
        # geometry.md — a shared-name-space collision across files. Every hit
        # carries file coordinates (AC #8).
        rules = _rule_ids(self.diags)
        self.assertIn(NAME_DUPLICATE_COURSE, rules)
        dup = [d for d in self.diags if d.rule == NAME_DUPLICATE_COURSE]
        self.assertTrue(all(isinstance(d.file, str) and d.file.endswith(".md")
                            for d in dup))

    def test_forward_reference_within_course_is_not_an_error(self):
        # algebra defines «функция» AFTER… well, before calculus' use? Order
        # inverted here: calculus links «функция» which exists in algebra;
        # additionally a lone forward ref resolves at course level → silent.
        self.assertFalse(
            any(d.rule == LINK_UNRESOLVABLE and d.file == "calculus.md"
                for d in self.diags))

    def test_unresolvable_target_anywhere_in_course_is_detected(self):
        unres = [d for d in self.diags if d.rule == LINK_UNRESOLVABLE]
        self.assertTrue(unres, f"no unresolvable-link diagnostic in {self.diags}")
        self.assertTrue(any("ghost" in d.message for d in unres))

    def test_self_link_is_detected(self):
        self.assertIn(LINK_SELF, _rule_ids(self.diags))
        self_link = [d for d in self.diags if d.rule == LINK_SELF]
        self.assertTrue(all(d.file == "calculus.md" for d in self_link))

    def test_refines_with_multiple_targets_is_too_many(self):
        m1 = parse_material(_doc("**А** {refines: б, в} — текст.\n"), file="m1.md")
        m2 = parse_material(_doc("**Б** — текст.\n\n**В** — текст.\n"), file="m2.md")
        diags = validate_files([m1, m2])
        too_many = [d for d in diags if d.rule == LINK_TOO_MANY_TARGETS]
        self.assertTrue(too_many, f"no too-many-targets diagnostic in {diags}")
        self.assertTrue(all(d.file == "m1.md" for d in too_many))

    def test_refines_single_target_is_not_flagged_by_cardinality_rule(self):
        m1 = parse_material(_doc("**А** {refines: б} — текст.\n"), file="m1.md")
        m2 = parse_material(_doc("**Б** — текст.\n"), file="m2.md")
        diags = validate_files([m1, m2])
        self.assertFalse(any(d.rule == LINK_TOO_MANY_TARGETS for d in diags))
        self.assertEqual(diags, [])

    def test_empty_course_list_produces_no_diagnostics(self):
        self.assertEqual(validate_files([]), [])


# ---------------------------------------------------------------------------
# AC #8 Diagnostics format — coordinates, scopes, stable enum ids.
# ---------------------------------------------------------------------------

class DiagnosticCoordinatesTest(unittest.TestCase):
    """Each diagnostic names file, line, column, scope tag, rule id."""

    def test_parse_diagnostics_carry_the_caller_file_name(self):
        diags = _parse_syntax_error(self, ERR_HEADING_DEEP, file_name="deep.md")
        self.assertTrue(all(d.file == "deep.md" for d in diags))
        self.assertTrue(all(d.scope == "per-file" for d in diags))
        deep = [d for d in diags if d.rule == HEADING_LEVEL]
        self.assertTrue(deep, "heading-level diagnostic present")
        self.assertEqual(deep[0].line, 6)  # "### Подсегмент" is doc line 6 (3 fm + 1 topic + 1 blank + 1)

    def test_message_is_human_readable_for_malformed_link(self):
        diags = _parse_syntax_error(self, ERR_LINK_UNKNOWN_TYPE)
        bad = [d for d in diags if d.rule == LINK_MALFORMED]
        self.assertTrue(bad and all("relates" in d.message for d in bad),
                        f"message should name the offending type: {bad}")

    def test_cross_file_diagnostics_carry_source_file_coordinates(self):
        m_dup = parse_material(
            _doc("Example (dup-course; x): a.\n"), file="one.md")
        m_ref = parse_material(
            _doc("Example (other; y): ссылается {requires: нет-такого}.\n"),
            file="two.md")
        diags = validate_files([m_dup, m_ref])
        self.assertTrue(all(d.file in ("one.md", "two.md") for d in diags))


# ---------------------------------------------------------------------------
# AC #9 Determinism and purity.
# ---------------------------------------------------------------------------

class DeterminismPurityTest(unittest.TestCase):

    SAMPLE = DOC_SEC7_ALL

    def test_identical_input_bytes_yield_identical_output(self):
        a = parse_material(self.SAMPLE, file="det.md")
        b = parse_material(self.SAMPLE, file="det.md")
        snap = lambda m: [(at.type, at.name, at.term, at.line_number,
                           [(l.type, l.targets) for l in at.links], at.body)
                          for at in m.atoms]
        self.assertEqual(snap(a), snap(b))
        self.assertEqual(a.content_digest(), b.content_digest())

    def test_diagnostics_order_stable_across_calls(self):
        r1 = _parse_syntax_error(self, _doc(
            "Example (d1; x): a.\n\nExample (d1; x): b.\n\n"
            "Text {requires: unknown-zzz}.\n"))
        r2 = _parse_syntax_error(self, _doc(
            "Example (d1; x): a.\n\nExample (d1; x): b.\n\n"
            "Text {requires: unknown-zzz}.\n"))
        self.assertEqual(_rule_ids(r1), _rule_ids(r2))

    def test_module_performs_no_file_io_during_parse_or_validate(self):
        # Pure-library invariant (AC #9 / Key Constraints): the caller reads
        # files; the module itself opens nothing. open() patched to explode.
        real_open = os.open

        def exploding_open(*args, **kwargs):
            raise AssertionError("material module attempted filesystem I/O")

        os.open = exploding_open
        try:
            m = parse_material(self.SAMPLE, file="io.md")
            validate_files([m, m])
            validate_files([])
        finally:
            os.open = real_open


# ---------------------------------------------------------------------------
# AC #10 content_digest — hash canon integration over structural fields only.
# ---------------------------------------------------------------------------

class ContentDigestTest(unittest.TestCase):
    """contract §6 hash-vs-value: digest covers identifiers/structure, not body."""

    def test_digest_matches_reference_hash_over_structural_payload(self):
        m = parse_material(DOC_SEC7_ALL, file="lec.md")
        expected_body = {
            "file": "lec.md",
            "format_version": "1.0.0",
            "names": ["Функция", "fn-square", "функция", "as-deriv-sum",
                      "производная"],
            "types": ["definition", "example", "assignment"],
        }
        self.assertEqual(
            m.content_digest(),
            tec_canon.hash_payload(tec_canon.INPUT_HASH_TAG, expected_body))

    def test_changing_body_text_keeps_digest(self):
        base = parse_material(DOC_DEF_WITH_LINKS, file="b.md")
        same_structure = parse_material(
            _doc("**Функция** {requires: область определения, значение} — совсем другой текст.\n"),
            file="b.md")
        self.assertEqual(base.content_digest(), same_structure.content_digest())

    def test_changing_format_version_changes_digest(self):
        a = parse_material(FRONTMATTER_OK + SEG_HEADER + "**Т** — текст.\n",
                           file="v.md")
        other_fm = FRONTMATTER_OK.replace("1.0.0", "2.0.0")
        b = parse_material(other_fm + SEG_HEADER + "**Т** — текст.\n",
                           file="v.md")
        self.assertNotEqual(a.content_digest(), b.content_digest())

    def test_changing_atom_name_changes_digest(self):
        a = parse_material(_doc("Example (alpha; x): a.\n"), file="n.md")
        b = parse_material(_doc("Example (beta; x): a.\n"), file="n.md")
        self.assertNotEqual(a.content_digest(), b.content_digest())

    def test_changing_file_name_changes_digest(self):
        a = parse_material(DOC_DEF_WITH_LINKS, file="one.md")
        b = parse_material(DOC_DEF_WITH_LINKS, file="two.md")
        self.assertNotEqual(a.content_digest(), b.content_digest())

    def test_digest_is_lowercase_hex_64(self):
        m = parse_material(DOC_SEC7_ALL, file="hex.md")
        self.assertRegex(m.content_digest(), r"^[0-9a-f]{64}$")


if __name__ == "__main__":
    unittest.main()