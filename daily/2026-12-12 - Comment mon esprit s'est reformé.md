Cette note fait suite à [[2026-12-12 - La mémoire comme changement d'état d'un graphe]]. Là-bas, la méthode : rejouer l'historique [[git]] du vault et détecter les moments où le graphe change d'état. Ici, la lecture : que disent ces changements de ce que j'ai appris, et de la façon dont ma [[memory|mémoire]] s'est réorganisée ?

Deux sources sont croisées. La *structure* : 410 états de `graph/`, 41 changements notoires (30 accommodations, 11 assimilations), 7 changements de type de graphe. Le *contenu* : pour chaque période, les notes qui naissent, celles qui deviennent des hubs, celles qui forment le cœur, et les thèmes des communautés.

Une précaution de lecture. Ce qui est mesuré, c'est le graphe. Dire « mon esprit », c'est une interprétation : le vault ne contient que ce que j'ai écrit, et une partie des notes a été rédigée ou restructurée avec l'aide d'agents.

# En une phrase

En février 2025, le vault est un cours de data science rangé en huit chapitres presque étanches. En décembre 2026, c'est un graphe dont le plus grand domaine porte sur la façon de capter, tracer et organiser la connaissance. Entre les deux, le centre de gravité s'est déplacé trois fois : des outils vers le machine learning, du machine learning vers un projet réel, puis de ce projet vers une ontologie.

| | Février 2025 | Décembre 2026 |
|---|---|---|
| Notes | 455 | 1 137 |
| Liens | 385 | 1 631 |
| Modularité | 0,85 | 0,64 |
| Notes reliées dans le continent | 70 % | 97 % |
| Cœur | 8 notes (k = 3) | 76 notes (k = 5) |
| Notes les plus reliées | [[Git]], Modeling, Evaluation, [[Don Norman's principles of Interaction Design]] | [[trainer]], [[Provenance]], [[process]], [[decision tree]], [[agent]] |
| Plus grand domaine | 24 notes, cours d'introduction (Python, deep learning) | 87 notes : [[Provenance]], [[SECI model of knowledge dimensions]], [[explicit knowledge]], [[subject-matter expert]], [[elicitation interview]] |

# 1. Février 2025 : un cours rangé en chapitres

Le premier état contient déjà 455 notes : un import, pas une croissance. Huit communautés de taille presque égale (16 à 24 notes) : le [[CRISP-DM Process]] et l'évaluation, les LLM et le RAG, les réseaux de neurones, les métriques ([[Precision]], matrice de confusion), la régression, l'IA au sens large, et un groupe sur l'interaction avec un [[ML system]].

La structure dit la même chose que le contenu. Modularité de 0,85 : les chapitres ne se parlent presque pas. Hiérarchie en arbre : chaque concept a un seul parent. Et le cœur du graphe n'est pas le machine learning : ce sont [[Git]], Github, les clés SSH, et les principes de Norman avec [[feedback loops|Feedback loops]]. Ce que je savais le plus densément à ce moment-là, c'était l'outillage et le design d'interaction. Le machine learning était encore une table des matières.

# 2. Avril 2025 : rien de nouveau, tout se relie

Entre le 17 et le 25 avril 2025, le vault gagne 8 notes et 308 liens (de 524 à 832). C'est le premier grand changement d'état, et il se fait presque sans donnée nouvelle.

- **Structure.** Quinze îlots rejoignent le continent, qui passe de 63 % à 83 % des notes. La modularité tombe de 0,84 à 0,75. Les notes cessent d'être des paires : la majorité relie désormais trois termes ou plus.
- **Contenu.** Le cœur change de nature. [[Git]] et Norman en sortent. Y entrent [[Neural network models]], [[Evaluation metrics]], [[Precision]], [[Large Language Model]], [[Bias]], Transformers, Hugging Face : 27 notes au lieu de 13. Deux domaines apparaissent qui n'existaient pas comme tels : l'IA responsable (Bias, Data privacy, Fair AI, Interpretability) et l'organisation des équipes (Agile, DevOps, Design thinking).

Lecture : c'est le moment où le cours devient un savoir. Je n'ai pas appris de nouveaux concepts, j'ai relié ceux que j'avais, et le machine learning a pris la place centrale que les outils occupaient. Le même mois naissent des notes d'un autre registre, [[risk]], [[control theory]], décision, pouvoir, loi d'airain de l'oligarchie, et surtout [[taxonomy]] et [[ontology]], qui entrent dans le cœur dès le 17 avril. La question « comment organiser ce que je sais » est posée, dix-neuf mois avant la migration qui y répondra.

# 3. Mai 2025 à janvier 2026 : le silence

Quatre états de mai à septembre 2025, aucun d'octobre à décembre. En juin 2025 naissent 22 notes sur les agents (AgentOps, identité d'agent, observabilité, gabarits de prompt), puis plus rien.

Le graphe d'avril 2026 a les mêmes hubs que celui d'avril 2025, dans le même ordre. Pour le détecteur, cette période n'existe pas : pas de changement d'état, donc pas de mémoire formée dans le vault. Ce que j'ai appris pendant ces mois est ailleurs.

# 4. Janvier à avril 2026 : le retour par les graphes et les agents

La reprise ne prolonge pas le cours. Elle arrive par deux thèmes nouveaux.

- **Les graphes eux-mêmes** : [[bipartite graph|graphe biparti]], multiparti, hétérogène, matrice d'adjacence, détection de communautés, projection de graphe.
- **L'outillage agentique** : [[Model Context Protocol (MCP)]], [[claude code|Claude code]], serveur et hôte MCP, session, mémoire, idempotence, équifinalité. Et autour, de quoi construire : OAuth, Django, Redis, PostgreSQL, Celery.

Une communauté de 33 notes se forme autour de Claude code, du contexte et de MCP : c'est le premier domaine du vault qui ne vient pas d'un cours.

Le 28 avril 2026, la hiérarchie cesse d'être un arbre : la part des concepts à parent unique passe sous 95 %, et continuera de baisser jusqu'à 89 %. Aucun commit isolé ne surprend ce jour-là, c'est un glissement. Mais il dit quelque chose : mes concepts commencent à appartenir à plusieurs catégories à la fois. Un cours range chaque chose à une place, une pratique non.

# 5. Juin 2026 : un projet réel prend le centre

Juin 2026 est le mois le plus actif de l'historique (73 états, 227 notes nouvelles). Deux événements.

**Le 11 juin, le cœur est remplacé.** C'est la plus forte surprise structurelle mesurée (z ≈ 94). Le cœur de 40 notes de machine learning cède la place à six notes très densément liées entre elles : [[clause classification heuristic]], [[Provenance]], bespoke, [[boilerplate]], [[term sheet]], [[model contract]]. Autour, le même mois : [[controlled vocabulary]], [[elicitation interview]], knowledge organization system.

Lecture : pour la première fois, le noyau de ma mémoire n'est pas un savoir général mais un travail précis, classer des clauses de contrat et tracer d'où vient chaque décision. Le machine learning n'a pas disparu, il est passé du centre à la périphérie proche.

**Le 28 juin, un second chantier se raccorde** : Excel contre Google Sheets (formules, mise en forme conditionnelle, macros, openpyxl), d'abord en îlots, puis fusionné au continent.

Entre les deux, le 26 juin, le « faux souvenir » : le dossier vidé par une synchronisation puis restauré neuf minutes plus tard. Le plus grand changement structurel de l'historique, et aucun apprentissage.

# 6. Juillet et août 2026 : la tentation du hub

En juillet, le graphe change de type : il gagne des hubs. Le 16 juillet, la note Data passe de 30 à 52 liens en un commit. Entre le 20 et le 25 juillet, 309 liens arrivent pour 4 notes nouvelles, et le cœur passe à 60 notes, où se mêlent pour la première fois le machine learning, les modèles et [[Knowledge graph]]. Deux nouveaux domaines atteignent la taille des anciens : les agents (77 notes) et les graphes (64 notes).

Le 10 août, le mouvement va à son terme : deux notes captent presque tout, AI (98 liens) et [[Artificial Intelligence (AI)]] (90 liens). Ce sont deux notes pour un même concept. Le même jour, les notes redeviennent majoritairement des paires.

Lecture : j'ai cherché à tout rattacher à un sommet. C'est une façon de mettre de l'ordre, mais elle appauvrit : rattacher une note à « AI » ne dit presque rien d'elle, et le doublon montre que le sommet lui-même n'était pas stabilisé. La structure en étoile est le symptôme d'une classification encore sans principe.

# 7. Novembre 2026 : l'ontologie, puis le ménage

Septembre et octobre préparent le terrain : arrivée de [[clarifeye]], normalisation des noms de notes, vocabulaire juridique (actionnaire, actions de préférence, statuts, fusions-acquisitions).

Le 22 novembre, deux changements d'état se suivent à quelques heures d'écart, et ils vont en sens contraire.

1. **L'ontologie devient le centre.** [[continuant]] (66 liens), [[generically dependent continuant]] (63) et [[information content entity]] (62) deviennent les notes les plus reliées. Elles forment le cœur avec [[Provenance]], [[clause classification heuristic]], [[model contract]] et [[boilerplate]]. Deux grandes communautés portent la distinction de BFO : celle des continuants (104 notes) et celle des processus, avec [[occurrent]], [[business process]] et le modèle SECI (106 notes).
2. **La migration (PR #13) retire 847 liens.** Le graphe passe de 1 945 à 1 098 liens sans perdre une note. Les hubs disparaissent : plus aucune note ne domine. Les liens typés atteignent 49 % du total. Les notes relient de nouveau plusieurs termes à la fois (77 %).

Lecture : la migration a remplacé des associations vagues par des relations dont le sens est dit, et elle a supprimé les grandes catégories fourre-tout de l'été. Le prix est visible : la composante géante retombe de 89 % à 58 % de l'ensemble des notes, parce qu'un lien qui ne pouvait pas être typé n'a pas été gardé. C'est le seul moment de l'historique où j'ai consolidé en oubliant.

# 8. Décembre 2026 : où en est cette mémoire

- **Le cœur est large et mixte** : 76 notes, où cohabitent [[trainer]], [[Provenance]], [[process]], [[decision tree]], [[agent]], Embeddings, [[clarifeye]], [[data]], [[sources]], [[information content entity]], [[artifact]] et le modèle SECI. Ce n'est plus un sujet, c'est un croisement.
- **Le plus grand domaine est la connaissance elle-même** : provenance, savoir explicite, expert métier, entretien d'élicitation. Le machine learning arrive juste derrière (85 notes), puis Clarifeye et ses sources (70).
- **La modularité est à son plus bas** (0,64) : les domaines s'interpénètrent.
- **Un tiers des notes n'est relié à rien** : 388 sur 1 137. Au sens de la thèse, elles sont stockées, pas mémorisées.

# Ce que disent les changements d'état, pris ensemble

**Le centre s'est déplacé de ce que j'apprenais vers ce que je fais.** Outils (février 2025), machine learning (avril 2025), classification de contrats (juin 2026), ontologie et processus (novembre 2026). Chaque déplacement est une accommodation au sens de Piaget : le cœur n'a pas grandi, il a été remplacé.

**Les grandes réorganisations se font sans notes nouvelles.** Le 25 avril 2025 : 8 notes, 308 liens. Du 20 au 25 juillet 2026 : 4 notes, 309 liens. Le 22 novembre 2026 : aucune note, 847 liens en moins. Les mois où je crée le plus de notes ne sont pas ceux où le graphe change d'état. C'est l'illustration la plus directe de la thèse : la donnée s'ajoute, la mémoire se forme quand on relie ou qu'on délie.

**Une note revient au centre à chaque fois que la structure se clarifie : [[Provenance]].** Elle naît le 11 juin 2026 directement dans le cœur et y reste jusqu'au 30 juillet. Elle en sort pendant toute la période des hubs (du 10 août au 22 novembre : le cœur est alors occupé par AI et le machine learning). Elle y revient le 22 novembre avec l'ontologie, y survit à la migration, et y est encore aujourd'hui. Les hubs de l'été sont passés, les catégories de BFO sont entrées puis ressorties du cœur, elle est revenue. Si un concept organise ma mémoire actuelle, c'est celui-là : savoir d'où vient ce qu'on sait.

**Quatre propriétés n'ont jamais changé** : continent, petit monde, modulaire, doté d'un cœur. Ce sont les invariants. Ce qui a bougé, c'est la forme des liens (une couche puis deux, des paires puis des relations à plusieurs termes, un arbre puis une polyhiérarchie, des hubs puis plus de hubs).

**Le graphe ne retient que ce que j'y écris.** Dix mois de 2025 n'y laissent aucune trace. Et le faux souvenir du 26 juin 2026 rappelle l'inverse : une trace structurelle énorme peut ne correspondre à aucun apprentissage.

![[graph_types.png]]

# Limites

- **Les naissances sont surévaluées en septembre et novembre 2026.** Les noms de notes ont été normalisés (minuscules) : une note renommée compte comme une note nouvelle. J'ai donc lu ces mois par leurs hubs, leur cœur et leurs communautés, pas par leurs naissances.
- **Les thèmes des communautés sont lus sur leurs cinq notes les plus reliées**, pas sur leur contenu complet. Je n'ai pas relu le texte des notes, sauf [[trainer]], qui est la fiche d'une API d'entraînement de Hugging Face : sa place de premier hub tient au nombre de wikilinks de la fiche, pas à son importance pour moi.
- **Les seuils des types de graphe sont des conventions** (voir `scripts/graph_types.py`).
- **Sources** : `stats/memory_events.md`, `stats/graph_types.md`, `site/memory_film/film.json`. Le film : [La mémoire du graphe](https://claude.ai/artifact/VsF5DnrtSvedKkHV5YuyVw).
