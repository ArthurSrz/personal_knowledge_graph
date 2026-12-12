# Types de graphe au fil du temps

410 états rejoués. Généré par `scripts/graph_types.py`.

## Profil : premier et dernier état

| type | indicateur | seuil | début | aujourd'hui | régime aujourd'hui |
|---|---|---|---|---|---|
| Arbre / hiérarchie | part des concepts à parent unique | 0.95 | 0.98 | 0.89 | polyhiérarchie (DAG) |
| Biparti | part des liens compatibles avec 2 classes | 0.95 | 0.91 | 0.70 | non biparti |
| Hétérogène (liens typés) | part des liens typés | 0.5 | 0.09 | 0.49 | surtout associatif |
| Hypergraphe | part des notes liant ≥ 3 termes | 0.5 | 0.38 | 0.83 | surtout n-aire |
| Multicouche | part de la couche minoritaire | 0.1 | 0.09 | 0.49 | multicouche |
| Temporel | rafales des commits (burstiness) | 0.3 | -1.00 | 0.45 | en rafales |
| Composante géante | part des notes reliées dans le continent | 0.5 | 0.70 | 0.97 | continent |
| Petit monde | σ = (C/C_rand)/(L/L_rand) | 1 | 7.46 | 24.03 | petit monde |
| Sans échelle | degré max / degré moyen | 10 | 5.82 | 8.95 | degrés homogènes |
| Modulaire | modularité Q | 0.3 | 0.85 | 0.64 | modulaire |
| Cœur–périphérie | k du cœur maximal | 3 | 3.00 | 5.00 | cœur dense |
| Intermédiarité | centralisation d'intermédiarité | 0.25 | 0.15 | 0.14 | ponts répartis |
| Densification | exposant a (liens ∝ notes^a) | 1 | n/a | 0.01 | s'étend |

## Changements de régime

| date | commit | type | de | vers | indicateur |
|---|---|---|---|---|---|
| 2025-02-23 | `c8fe13eaef` | Temporel | rythme régulier | en rafales | 0.29 → 0.34 |
| 2025-02-23 | `f4149a2d42` | Multicouche | monocouche | multicouche | 0.09 → 0.12 |
| 2025-04-25 | `2bd199f4c2` | Hypergraphe | surtout des paires | surtout n-aire | 0.50 → 0.50 |
| 2026-03-31 | `f3df2190f9` | Densification | se densifie | s'étend | 1.06 → 0.92 |
| 2026-04-28 | `f76369337d` | Arbre / hiérarchie | arbre | polyhiérarchie (DAG) | 0.95 → 0.95 |
| 2026-06-14 | `727a108afd` | Densification | s'étend | se densifie | 0.94 → 1.03 |
| 2026-06-15 | `e686538e4d` | Temporel | en rafales | rythme régulier | 0.33 → 0.30 |
| 2026-07-16 | `543353a54f` | Sans échelle | degrés homogènes | hubs (queue lourde) | 8.31 → 13.52 |
| 2026-07-20 | `2e71cd65de` | Temporel | rythme régulier | en rafales | 0.29 → 0.31 |
| 2026-07-30 | `70a66f3599` | Intermédiarité | ponts répartis | un pont dominant | 0.18 → 0.26 |
| 2026-08-10 | `de036cb7ff` | Intermédiarité | un pont dominant | ponts répartis | 0.26 → 0.24 |
| 2026-08-10 | `52b02ab8a3` | Hypergraphe | surtout n-aire | surtout des paires | 0.55 → 0.42 |
| 2026-09-22 | `8927f62296` | Densification | se densifie | s'étend | n/a → -2.83 |
| 2026-11-20 | `db29b32092` | Densification | s'étend | se densifie | 0.76 → 1.44 |
| 2026-11-22 | `e15e679eec` | Hypergraphe | surtout des paires | surtout n-aire | 0.42 → 0.77 |
| 2026-11-22 | `e15e679eec` | Densification | se densifie | s'étend | 2.82 → -1.42 |
| 2026-11-26 | `9ff652e5f3` | Sans échelle | hubs (queue lourde) | degrés homogènes | 10.08 → 9.94 |
