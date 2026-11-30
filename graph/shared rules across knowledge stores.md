---
dcterms:type: Situation
skos:related:
  - "[[knowledge base]]"
  - "[[single source of truth]]"
  - "[[skills]]"
  - "[[clarifeye]]"
---
Several [[knowledge base]]s run the same method on different topics (one store per process, for instance), and the method's rules, templates and reference vocabulary are kept in one master store that the others link to read-only.

Mechanism: each store keeps its own [[sources]], artifacts and agent. Nothing is sent to the dependent stores: at every run, when needed, the agent of a dependent store searches the master's sources and reads its artifacts through the link, and gets the result back. A rule changed in the master therefore applies at the next call, in every store.

Constraints:
- The rules must stay a [[single source of truth]]: a reusable instruction (a skill) reads them live from the master store instead of copying them, or the copies drift.
- A link exposes only what it is configured to share: artifacts (all or some), the library, and chosen navigation tools. Organisation-level assets such as a design template are not shared by a link and must be added to each store explicitly.
- Reading through a link is slower than reading locally: a task that consults the master often needs the master's navigation tools shared too, not search alone.
- A finding made in one store (a missing rule, a vocabulary gap) belongs in the master, where every store benefits.

Drawing it: show a call and a result between each dependent store's agent and the master, not one line fanning out from the master, which reads as a one-time copy.
