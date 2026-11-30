---
skos:related:
  - "[[artifact]]"
  - "[[content curation]]"
  - "[[MCP server]]"
  - "[[knowledge base]]"
  - "[[agent observability]]"
skos:scopeNote:
---
Knowledge-curation platform organised in [[knowledge]] stores. Each store holds curated [[artifact]]s (a [[brief]], playbooks, a [[concept map]]), its [[sources]] (the document library) and its own agent, Clara, which works on that store's sources and artifacts; external agents read and write them through an [[MCP server]].

Its core loop is [[content curation]]: collect, evaluate through [[feedback]], update.

**How knowledge comes in.** Documents uploaded to the sources; interviews run by Clara, in text or by voice, asynchronously; meetings Clara joins as a participant, whose call start and end bound the workshop's duration; experts editing an artifact directly, every edit kept in the store's change log. Other store sections: Inbox, Signals (meant for agentification, optional in a capture project) and "Put knowledge to work", which works by default on a store and across the whole instance.

**How stores connect.** A store can be linked to another (a master store). The link is configured: which artifacts (all or some), whether the library, and which navigation tools (search, document outline, document retrieval, chunk reading) are shared, always read-only. Nothing is copied: at every run, when needed, the dependent store's agent searches the master's sources and reads its artifacts, and gets the result back. This keeps one [[single source of truth]] (see [[shared rules across knowledge stores]]). Organisation-level assets such as design templates are not shared by a link; each store gets them explicitly.

**How stores are born.** An organisation defines knowledge-store templates: the artifacts each new store gets (see [[artifact]] for the definition fields), the scoping topics, skills, MCP servers and design templates. Built-in templates can be hidden per organisation.

**Observability.** Each interview is one traced session; its active time is the sum of its sittings, a pause of more than about ten minutes marking a break rather than work (see [[agent observability]]).
