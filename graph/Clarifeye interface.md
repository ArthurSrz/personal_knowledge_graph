---
dcterms:type: ConceptScheme
skos:related:
  - "[[clarifeye]]"
---
Concept scheme of the labels of the Clarifeye **Standard interface**, as an admin sees it on eu.app.clarifeye.ai (surveyed 2026-12-07, read only, checked against `frontend/app/config/navigation-sme.ts`).

Its notes are individuals (one rubric or tab each), named `<label> (Clarifeye interface)`. Hierarchy stays inside this scheme (a tab is part of its rubric); links to the domain are mappings only (`skos:exactMatch`, `closeMatch`, `broadMatch`, `narrowMatch`, `relatedMatch`), and the mapping chosen records how far the label is from the concept. The gate refuses any hierarchy across the two schemes.

Scope: the Standard interface only. The Technical interface (Knowledge data, AI context, Processing) is left out; it names the same items differently (its "Feedback" is the Standard "Signals").

What a member sees depends on permissions: without `sources:write`, the Sources rubric shows only Document Library.

See [[sibling menu items divided by different principles]] and the default scheme, [[personal knowledge graph]].
