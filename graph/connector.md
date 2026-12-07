---
iso-thes:broaderGeneric: "[[computer program]]"
kg:uses: "[[information integration]]"
skos:closeMatch: "wd:Q1172333"
skos:scopeNote:
  - "No Wikidata QID for a software connector; closeMatch to data synchronization (Q1172333), the process a connector runs."
  - "Deviation: broaderGeneric computer program is not backed by Wikidata (no item to check P279 against); asserted from the platform code, where a connector is a program that syncs documents."
---
A program that keeps documents from an external system (Google Drive, SharePoint…) synchronised into a store: it copies them in and refreshes them, unlike an [[MCP server]], which is called live and stores nothing. In [[clarifeye]], documents brought by a connector carry `source = connector` and join the [[document library]].
