# Knowledge Model
id: knowledge-model
Version: 0.1.0
Status: draft
Abstraction: conceptual
changelog-path: CHANGELOGS/knowledge-model.changes.md

The knowledge model of ai_tutor: how teaching content is structured as
senses, concepts and terms, how material is organized into atoms, how
atoms are named and linked. Split from `project-concept` v0.8.0
(sections 4–7 there); open questions on these rules remain in the
concept (`project-concept` §6).

## 1. Teaching Concept

- A **sense** is information containing elements and connections
  between them, fitting into the working memory of a human brain.
- A **concept** is a unit of knowledge uniting several senses of one
  entity, denoted in language by a **term**.
- Cardinality: many senses → one concept → one term. Materials are
  given to the Student in atoms that contain one sense each; concepts
  are formed by gradually filling them with senses.
- A definition gives only the main sense of the concept; the concept
  is replenished with a sense when the term is refined.
- Before a term's definition is met, the term may be used in material
  text as an ordinary natural-language word — except where the everyday
  sense does not match the term's sense. That exception is a judgment
  of the Professor.

## 2. Learning Material Structure

Hierarchy: **lecture (file) → topic → segment → atom**. Materials
comprise several lecture files.

- An **atom** is the minimal unit of learning material: a definition,
  an example or an assignment (three types; an "extension" is the
  effect of an `extends` link, §4, not a fourth type). Atoms are
  separated by a blank line; blank lines inside code do not count.
- A **definition** is an atom without a marker. Its name (the term)
  appears inside, highlighted as bold; bold markup inside a definition
  is reserved for term designation only.
- An **example** or an **assignment** begins with a marker carrying a
  mandatory name and an optional related term
  (`Example (name; term):`, `Assignment (name; term):` — the concrete
  marker text is a format-level detail, `project-concept` §5). They may hold concrete
  content or directives for the Docent to generate content during a
  study session.
- A **topic** is a section beginning with a level-2 heading (`##`) and
  containing several segments.
- A **segment** is a group of atoms inside a topic, beginning with a
  level-3 heading (`###`), roughly one lecture slide in volume and
  content. A segment has no name of its own and is not a unit of
  progress (progress stays per atom); its mastery is always computable
  from its atoms. A segment is one portion of new material at an
  explanation step. Segment titles are unique within a topic; a repeat
  is an error.
- An atom inherits its topic and segment from its position in the
  file; a new topic heading resets the current segment — a segment
  does not cross a topic boundary. Headings of level 4 and deeper are
  not supported.

## 3. Naming and Identity

- Every atom has a name: a unique identifier within the whole course.
  Atom names, term names and sense names share one namespace, and
  uniqueness is enforced across all three (the single namespace is the
  operator's decision; the author therefore tracks atom, term and
  sense names in one shared space).
- Repeated names are errors — including an example/assignment name
  equal to a term.
- For a definition, the name is its term; for an extension, a unique
  sense name (§4). For an example or assignment, the name is the
  first element of the marker parentheses.
- Name comparison is exact, without morphology. A name is independent
  of file, topic and content: editing an atom or its surroundings never
  changes its name.

Known tension (`project-concept` OQ-1): names are compared exactly while terms in links
are compared by morphological base (§4) — two different equivalence
relations over one namespace; how they interact when they disagree is
unresolved.

## 4. Atom Links

- In links, terms are compared by morphological base: "функция" and
  "функцию" are the same term.
- A definition may declare links in the form `term (X: A, Y: B, C)`,
  where A, B, C are terms and X, Y are link types.
- Position X: **refines** — a new term is introduced that adds to the
  sense of a concept; **extends** — the sense is added without a new
  term. Only one term follows X. With `extends`, every sense carries a
  unique sense name; redefining the term is forbidden.
- Position Y: **requires** — understanding the current definition
  requires understanding the linked terms. A term may be linked to
  several terms, including ones not yet defined in the course.
- Links are one-directional: if D refines, extends or requires E,
  none of this holds in the reverse direction.
- For atoms other than definitions, the link is the second element of
  the marker parentheses: `Example (fn-simple; function):`. The link
  type is not labeled in this form (`project-concept` OQ-2).

Link closure rule: a forward reference to a term not yet defined in the
course is legal; a link that cannot be resolved anywhere in the
curriculum, and a link from an atom to itself, are errors.
