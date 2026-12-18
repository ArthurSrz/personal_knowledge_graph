Une donnée n'est pas encore une [[memory|mémoire]]. Elle le devient quand elle modifie l'état global de ce qui est déjà stocké : quand, pour l'accueillir, il faut s'arrêter et que quelque chose, dans l'ensemble, se réarrange.

C'est ce qui manque aux représentations courantes de la mémoire agentique. On y décrit une succession de *types de données* : des suites de messages pour la mémoire à court terme, un [[knowledge graph]] pour la mémoire à long terme, des traces de raisonnement pour la mémoire procédurale. On ne dit jamais à quel moment l'une de ces données a *changé l'état* du système. Or c'est précisément ce moment qui fait mémoire.

Je propose ici de prendre la [[graph theory|théorie des graphes]] comme proxy : l'état d'une mémoire, c'est l'état structurel d'un [[graph|graphe]], et la [[knowledge|connaissance]] se loge en grande partie dans la *restructuration* du graphe qui suit l'ajout d'une donnée. Pour ne pas en rester à la thèse, j'ai rejoué l'historique [[git]] de ce vault (plus de 400 états de `graph/` depuis février 2025) et cherché les moments où il s'est réorganisé.

# 1. Ce que dit (et ne dit pas) Bergson

La thèse est souvent attribuée à Bergson, et l'anthologie *Mémoire et vie* (textes choisis par [[Gilles Deleuze]], PUF, 1957) en rassemble les pièces. Le texte source est *Matière et mémoire* (1896). Il faut le lire avec précision, parce que Bergson dit à la fois plus et moins que « une mémoire se crée à chaque changement d'état notoire ».

- Il distingue deux mémoires. La **mémoire-habitude**, motrice, s'acquiert par répétition : c'est un mécanisme monté dans le corps. Le **souvenir pur** (ou mémoire-image) enregistre, lui, chaque moment de notre durée.
- Pour Bergson, le passé se conserve *en entier*. Ce qui est sélectif, ce n'est pas l'enregistrement mais l'**actualisation** : l'« attention à la vie » ne fait descendre dans le présent que les souvenirs utiles à l'[[action]].
- L'image du **cône** (sommet = le présent agissant, base = la totalité du passé) dit que *toute* la mémoire est présente à chaque niveau, plus ou moins contractée. Un souvenir ne s'ajoute pas comme une pièce à un stock : il modifie le niveau de tension de l'ensemble.

C'est ce troisième point qui fonde notre approche. Bergson ne fournit pas un critère de *déclenchement* de l'encodage, mais il fournit l'idée que la mémoire est un *tout* dont chaque ajout [[change]] l'état. Le critère de déclenchement, c'est la psychologie expérimentale qui le donne.

# 2. Ce que dit la psychologie de la mémoire

**Épisodique, sémantique.** Tulving (1972) sépare la mémoire des événements datés (épisodique) de celle des faits et concepts (sémantique). Le vault est une mémoire sémantique dont l'historique [[git]] est la mémoire épisodique : chaque [[commit]] est un épisode daté.

**Les frontières d'événement : la mémoire se découpe là où la prédiction échoue.** L'*Event Segmentation Theory* (Zacks, Speer, Swallow, Braver & Reynolds, 2007) pose que nous maintenons en continu un modèle de la [[situation]]. Quand l'erreur de prédiction augmente brusquement, nous posons une frontière : le modèle est remis à jour et l'épisode est encodé. C'est la version expérimentale de l'« arrêt » sur image.
- L'hippocampe répond aux frontières d'événement d'un film, et d'autant plus que la frontière est saillante (Ben-Yakov & Henson, 2018, *Journal of Neuroscience*, « The hippocampal film editor »).
- L'ordre des éléments est mieux retenu *à l'intérieur* d'un contexte qu'*à travers* une frontière (DuBrow & Davachi, 2013) : la frontière découpe le continu en unités.

**Les schémas : un ajout est mémorisé en fonction de ce qu'il dérange.** Depuis Bartlett (*Remembering*, 1932), on sait que l'on se souvient à travers des schémas. Tse et al. (2007, *Science*) montrent que des rats qui disposent d'un schéma consolident une nouvelle association en un seul essai. Van Kesteren, Ruiter, Fernández & Henson (2012, *Trends in Neurosciences*, modèle SLIMM) en tirent une loi à deux régimes :
- l'[[information]] **congruente** avec un schéma est intégrée vite, par le cortex préfrontal médian ;
- l'[[information]] **nouvelle**, incongruente, passe par l'hippocampe et force un encodage distinct.

**Assimilation et accommodation.** Piaget (*La naissance de l'intelligence chez l'enfant*, 1936 ; *L'équilibration des structures cognitives*, 1975) nomme les deux issues possibles d'un ajout. Soit la structure absorbe le nouveau sans changer (**assimilation**), soit elle doit se transformer pour l'accueillir (**accommodation**). Thagard (*Conceptual Revolutions*, 1992) décrit les révolutions scientifiques exactement en ces termes de graphe : *[[branch]] jumping* (un [[concept]] [[change]] de branche) et *tree switching* (on [[change]] le principe même de l'arbre).

**Consolidation et reconsolidation.** La théorie des systèmes d'apprentissage complémentaires (McClelland, McNaughton & O'Reilly, 1995) explique pourquoi deux mémoires coexistent : un système rapide (l'hippocampe) capture les épisodes, un système lent (le néocortex) les intègre sans écraser la structure existante. Et un souvenir rappelé redevient labile et doit être reconsolidé (Nader, Schafe & LeDoux, 2000) : la mémoire est réécrite chaque fois qu'on la touche.

**La mémoire sémantique est déjà un graphe.** L'activation diffuse de Collins & Loftus (1975) fait de la mémoire sémantique un réseau où l'activation se propage le long des liens. Steyvers & Tenenbaum (2005, *Cognitive Science*) trouvent dans les associations de mots, WordNet et Roget la même structure : petit monde, distribution des degrés en loi de puissance. Ils l'expliquent par une croissance où les nouveaux mots se rattachent aux concepts déjà très connectés. Hills et al. (2009, *Psychological Science*) nuancent : chez l'enfant, c'est plutôt l'environnement qui guide l'acquisition (*preferential acquisition*). Enfin, Behrens et al. (2018, *Neuron*) proposent que les « cartes cognitives » hippocampiques organisent toute connaissance, spatiale ou non, comme un graphe d'états et de transitions.

# 3. Les types de graphes, lus comme des actes de connaissance

Chaque type ou propriété de graphe correspond à une manière de tenir une connaissance. C'est ce qui permet de lire un *changement* de type ou de propriété comme un acte de mémoire.

| Type ou propriété                                                                   | Ce que cela dit d'un état de mémoire                                                                                        | Référence                                          |
| ----------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| Arbre, [[decision tree\|arbre de décision]], hiérarchie (DAG)                       | catégoriser : un [[concept]] a une place, un parent ; c'est la [[taxonomy\|taxonomie]]                                      | Thagard 1992                                       |
| [[bipartite graph\|Biparti]], [[Multipartite graph\|multiparti]]                    | relier deux sortes d'objets : épisodes ↔ concepts, instances ↔ classes                                                      | —                                                  |
| [[heterogeneous graph\|Hétérogène]], [[property graph model\|graphe de propriétés]] | des liens *typés* : savoir *comment* deux choses sont reliées, pas seulement *qu'*elles le sont                             | —                                                  |
| Hypergraphe, complexe simplicial                                                    | un épisode lie n termes à la fois ; c'est irréductible à des paires                                                         | Battiston et al. 2020                              |
| Multicouche                                                                         | plusieurs mémoires sur les mêmes nœuds (ici : la couche typée du frontmatter, la couche associative des wikilinks du texte) | Kivelä et al. 2014                                 |
| Temporel                                                                            | l'ordre des liens compte ; c'est la mémoire épisodique                                                                      | Holme & Saramäki 2012                              |
| Graphe aléatoire, composante géante                                                 | sous un seuil de liens, des îlots ; au-dessus, d'un coup, un continent : l'*insight* comme transition de phase              | Erdős & Rényi 1960                                 |
| Petit monde                                                                         | [[clustering]] local fort, chemins courts : le rappel associatif rapide                                                     | Watts & Strogatz 1998                              |
| Modulaire ([[community detection\|communautés]])                                    | des domaines ; un schéma consolidé est une communauté stable                                                                | Newman 2006 ; Blondel et al. 2008                  |
| Cœur–périphérie, k-cœurs                                                            | le noyau de ce qui est su solidement, la périphérie de ce qui est en cours d'acquisition                                    | Borgatti & Everett 2000 ; Seidman 1983             |


## 3 bis. Ces types, mesurés sur le vault au fil des commits

Chaque ligne du tableau reçoit un indicateur et un seuil conventionnel ; un changement de régime doit tenir cinq états de suite pour compter. Calcul : `scripts/graph_types.py`, détail dans `stats/graph_types.md`.

![[graph_types.png]]

**Ce qui n'a jamais changé** (410 états, du 14/01/2025 au 12/12/2026) : le vault a toujours été un *continent* (70 % puis 97 % des notes reliées dans la composante géante), un *petit monde* (σ de 7 à 24), *modulaire* (Q de 0,85 à 0,64) et doté d'un *cœur* (k de 3 à 5). Ce sont les invariants de cette mémoire. Il n'a jamais été biparti (0,91 puis 0,70).

**Les changements de type :**

| date | [[commit]] | de | vers | indicateur |
|---|---|---|---|---|
| 23/02/2025 | `f4149a2d42` | monocouche | multicouche | couche typée : 9 % → 12 % des liens |
| 25/04/2025 | `2bd199f4c2` | surtout des paires | surtout n-aire (hypergraphe) | notes liant ≥ 3 termes : passe 50 % |
| 28/04/2026 | `f76369337d` | arbre | polyhiérarchie (DAG) | concepts à parent unique : passe sous 95 % |
| 16/07/2026 | `543353a54f` | degrés homogènes | hubs (queue lourde) | degré max / moyen : 8,3 → 13,5 |
| 10/08/2026 | `52b02ab8a3` | surtout n-aire | surtout des paires | 55 % → 42 % |
| 22/11/2026 | `e15e679eec` | surtout des paires | surtout n-aire | 42 % → 77 % (migration PR #13) |
| 26/11/2026 | `9ff652e5f3` | hubs | degrés homogènes | 10,1 → 9,9 |

Lecture : la mémoire a d'abord gagné une seconde couche, puis ses notes ont cessé d'être des paires (le même jour que la fusion des îlots, section 7). Un an plus tard la taxonomie a cessé d'être un arbre : des concepts ont pris plusieurs parents. La migration de novembre 2026 a fait deux choses à la fois : elle a presque amené les liens typés à parité (49 %, seuil de 50 % non franchi) et elle a dissous les hubs apparus en juillet.

Trois lignes sont à lire avec prudence. *Temporel* mesure le rythme des commits, pas le graphe. *Intermédiarité* ne franchit son seuil que onze jours (30/07 au 10/08/2026). *Densification* est instable : l'exposant local diverge dès que le nombre de notes bouge peu, ses bascules ne sont pas fiables.

# 4. Mesurer un changement d'état

Si un état de mémoire est un ensemble d'invariants structurels, un changement d'état se mesure comme une [[distance]] entre deux graphes. Les mesures existent :
- la **[[distance]] d'édition** (combien de nœuds et de liens ajoutés ou retirés) ; c'est la mesure naïve, qui confond écrire beaucoup et changer beaucoup ;
- **DeltaCon** (Koutra, Vogelstein & Faloutsos, 2013), qui compare les affinités entre nœuds plutôt que les arêtes brutes ;
- la **[[distance]] spectrale** entre les spectres de laplaciens, qui résume la forme globale (connexité, goulots, communautés) ;
- la **comparaison de partitions** par [[information]] mutuelle normalisée (Danon et al., 2005) ;
- la **détection de points de rupture** dans les réseaux évolutifs (Peel & Clauset, 2015, AAAI), qui teste si la structure à grande échelle a changé de régime ; voir aussi la revue de Ranshous et al. (2015) sur les anomalies dans les graphes dynamiques.

# 5. Ce que fait (et ne fait pas) la mémoire agentique

- **CoALA** (Sumers, Yao, Narasimhan & Griffiths, 2023) est la taxonomie de référence : mémoire de travail, épisodique, sémantique, procédurale. C'est exactement la description « par types de données » que je critique. Elle dit *où* sont les données, pas *quand* elles changent l'état.
- **Generative Agents** (Park et al., 2023) et **MemGPT** (Packer et al., 2023) gèrent un flux de souvenirs et une hiérarchie de mémoire, avec des scores de récence, d'importance et de pertinence. L'importance est notée souvenir par souvenir, jamais par l'effet du souvenir sur l'ensemble.
- **HippoRAG** (Gutiérrez et al., 2024) s'inspire de l'indexation hippocampique, mais pour la *récupération*, pas pour la formation de la mémoire.
- **Zep / Graphiti** (Rasmussen et al., 2025) tient un graphe bi-temporel : chaque fait a une période de validité et une date d'[[ingestion]], et rien n'est effacé. C'est un vrai journal des états, mais il ne qualifie pas les changements.
- **A-MEM** (Xu et al., NeurIPS 2025) s'en approche le plus côté graphe. Inspiré du Zettelkasten, chaque nouveau souvenir peut *réécrire* les descriptions et les liens des souvenirs anciens (« [[memory]] evolution ») : l'ajout modifie l'état.
- **EM-LLM** (Fountas et al., ICLR 2025) s'en approche le plus côté psychologie. Il découpe le flux de tokens en épisodes là où la **surprise bayésienne** du modèle augmente, puis affine les frontières par un critère de graphe (cohésion interne, séparation externe). C'est l'Event Segmentation Theory implémentée.
- Une revue récente (Yang et al., 2026, « [[Graph]]-based [[Agent]] [[Memory]]: [[Taxonomy]], Techniques, and Applications ») fait de l'**évolution** une étape du cycle de vie de la mémoire, à côté de l'extraction, du stockage et de la récupération. Mais l'évolution y reste une opération de maintenance, pas le critère même de ce qui fait mémoire.

Aucun de ces systèmes ne pose la question dans l'autre sens : *cette donnée a-t-elle changé l'état du graphe ?* Si non, elle est stockée, pas mémorisée.

# 6. Proposition : la mémoire comme *accommodation*

1. **Un état de mémoire** est un vecteur d'invariants structurels : nombre de nœuds et de liens, composante géante, modularité et partition en communautés, k-cœur principal, spectre, profondeur hiérarchique.
2. **Un changement d'état** est un vecteur de signaux entre deux états : croissance, fusions de composantes, déplacement des communautés (1 − NMI), déplacement des centralités (1 − Spearman des intermédiarités), [[distance]] spectrale, déplacement du cœur ([[distance]] de Jaccard).
3. **Un changement devient notoire** quand il surprend : quand ses signaux s'écartent de la ligne de base des derniers changements (z-score sur une fenêtre glissante). C'est l'erreur de prédiction de l'Event Segmentation Theory, appliquée au graphe.
4. **Un changement notoire est soit une assimilation** (beaucoup de matériau nouveau, mais les communautés, le cœur et les ponts tiennent : le schéma absorbe), **soit une accommodation** (la structure elle-même bouge). Seule l'accommodation produit une connaissance qui n'était pas dans les données ajoutées : c'est la restructuration qui l'a fabriquée.

Ce cadre s'appuie sur ce que le vault fait déjà : l'[[event sourcing]] de [[git]], où chaque état est une projection du journal des [[change|changements]], et le logic gate, qui refuse les états incohérents. Il lui ajoute une troisième fonction : *qualifier* les états.

# 7. Le film du vault

Le détecteur (`scripts/memory_events.py`) rejoue chaque [[commit]] qui touche `graph/`. Le film (`scripts/memory_film.py`, lecteur dans `site/memory_film/`) montre le graphe se construire et s'arrête sur chaque accommodation.

**Règle retenue.** Un changement est notoire seulement si un signal *structurel* surprend (z ≥ 3 par rapport aux 20 transitions précédentes, avec un plancher absolu). La croissance seule, écrire beaucoup, ne fait jamais mémoire. Le changement est une **accommodation** si le schéma lui-même bouge (fusion d'îlots, redécoupage des communautés, changement du cœur), une **assimilation** si seuls les chemins se réorganisent à l'intérieur d'un schéma qui tient (centralités, spectre). C'est la lecture SLIMM et piagétienne.

**Résultats.** 410 états de `graph/` du 17 février 2025 au 12 décembre 2026 : de 455 notes et 385 liens à 1 137 notes et 1 631 liens. La modularité baisse de 0,85 à 0,64 : le graphe passe d'îlots thématiques à un tissu plus intégré. Sur 409 transitions, **41 sont notoires : 30 accommodations, 11 assimilations**. Une sur dix : le reste a été stocké, pas mémorisé.

![[memory_events.png]]

Les plus fortes (détail dans `stats/memory_events.md`) :
- **11 juin 2026, le cœur [[change]]** (z ≈ 94). Huit notes du domaine contractuel ([[clause]], heuristique de [[classification]], [[Provenance]]…) et 24 liens suffisent à redéfinir le k-cœur principal. Peu de matériau, beaucoup de restructuration : c'est l'accommodation dans sa forme la plus pure.
- **25 avril 2025, des îlots fusionnent** (z ≈ 50). En trois commits et sans *aucune* nouvelle note (+30, +187, +17 liens), le RAG, les métriques d'évaluation et le déploiement se raccordent au continent principal. C'est l'*insight* d'Erdős–Rényi : de la connaissance née uniquement de liens.
- **22 novembre 2026, la migration ontologique.** Le merge de la PR #13 retire 847 liens. Les commits voisins ajoutent la hiérarchie BFO (`continuant`, `generically dependent continuant`, `information content entity`) : le principe même de l'arbre [[change]]. C'est le *tree switching* de Thagard, mesuré.
- **Un faux souvenir, à écarter : le 26 juin 2026**, `graph/` est vidé puis restauré à neuf minutes d'intervalle (−1 283 liens, puis +811 notes). Le détecteur le classe en accommodation à juste titre sur le plan structurel, mais c'est un incident de synchronisation. Une mémoire agentique aura besoin, comme l'hippocampe, d'un critère de *réalité* en plus du critère de surprise.

**Le film.** Le clip `site/memory_clip/clip.mp4` (1 min 46) rejoue l'historique et s'arrête sur les neuf plus fortes accommodations : la caméra plonge sur les notes en cause, leurs liens s'allument. Le lecteur interactif `site/memory_film/` permet d'avancer état par état.

# Bibliographie

- Bartlett, F. C. (1932). *Remembering: A Study in Experimental and Social Psychology*. Cambridge University Press.
- Barabási, A.-L. & Albert, R. (1999). Emergence of scaling in random networks. *Science*, 286, 509–512.
- Battiston, F. et al. (2020). Networks beyond pairwise interactions: structure and dynamics. *[[Physics]] Reports*, 874, 1–92.
- Behrens, T. E. J. et al. (2018). What is a cognitive map? Organizing [[knowledge]] for flexible behavior. *Neuron*, 100(2), 490–509.
- Ben-Yakov, A. & Henson, R. N. (2018). The hippocampal film editor: sensitivity and specificity to event boundaries in continuous experience. *Journal of Neuroscience*, 38(47), 10057–10068 (erratum publié depuis).
- Bergson, H. (1896). *Matière et mémoire*. Alcan. — (1957). *Mémoire et vie*, textes choisis par G. Deleuze. PUF.
- Blondel, V. D., Guillaume, J.-L., Lambiotte, R. & Lefebvre, E. (2008). Fast unfolding of communities in large networks. *Journal of Statistical Mechanics*, P10008.
- Borgatti, S. P. & Everett, M. G. (2000). Models of core/periphery structures. *Social Networks*, 21(4), 375–395.
- Collins, A. M. & Loftus, E. F. (1975). A spreading-activation theory of semantic processing. *Psychological Review*, 82(6), 407–428.
- Danon, L., Díaz-Guilera, A., Duch, J. & Arenas, A. (2005). Comparing community structure identification. *Journal of Statistical Mechanics*, P09008.
- DuBrow, S. & Davachi, L. (2013). The influence of [[context]] boundaries on [[memory]] for the sequential order of events. *Journal of Experimental Psychology: General*, 142(4), 1277–1286.
- Erdős, P. & Rényi, A. (1960). On the evolution of random graphs. *Publications of the Mathematical Institute of the Hungarian Academy of Sciences*, 5, 17–61.
- Fountas, Z. et al. (2025). Human-inspired episodic [[memory]] for infinite [[context]] LLMs. *ICLR 2025*. arXiv:2407.09450.
- Freeman, L. C. (1977). A set of measures of [[centrality]] based on betweenness. *Sociometry*, 40(1), 35–41.
- Gutiérrez, B. J. et al. (2024). HippoRAG: neurobiologically inspired long-term [[memory]] for large language models. *NeurIPS 2024*.
- Hills, T. T., Maouene, M., Maouene, J., Sheya, A. & Smith, L. (2009). Longitudinal analysis of early semantic networks: preferential attachment or preferential acquisition? *Psychological Science*, 20(6), 729–739.
- Holme, P. & Saramäki, J. (2012). Temporal networks. *[[Physics]] Reports*, 519(3), 97–125.
- Kivelä, M. et al. (2014). Multilayer networks. *Journal of Complex Networks*, 2(3), 203–271.
- Koutra, D., Vogelstein, J. T. & Faloutsos, C. (2013). DeltaCon: a principled massive-[[graph]] similarity function. *SIAM SDM 2013*.
- Leskovec, J., Kleinberg, J. & Faloutsos, C. (2005). Graphs over time: densification laws, shrinking diameters and possible explanations. *KDD 2005*.
- McClelland, J. L., McNaughton, B. L. & O'Reilly, R. C. (1995). Why there are complementary [[learning]] systems in the hippocampus and neocortex. *Psychological Review*, 102(3), 419–457.
- Nader, K., Schafe, G. E. & LeDoux, J. E. (2000). Fear memories require protein synthesis in the amygdala for reconsolidation after retrieval. *Nature*, 406, 722–726.
- Newman, M. E. J. (2006). [[Modularity]] and community structure in networks. *PNAS*, 103(23), 8577–8582.
- Packer, C. et al. (2023). MemGPT: towards LLMs as operating systems. arXiv:2310.08560.
- Park, J. S. et al. (2023). Generative agents: interactive simulacra of human behavior. *UIST 2023*.
- Peel, L. & Clauset, A. (2015). Detecting [[change]] points in the large-scale structure of evolving networks. *AAAI 2015*, 29(1), 2914–2920.
- Piaget, J. (1936). *La naissance de l'intelligence chez l'enfant*. Delachaux et Niestlé. — (1975). *L'équilibration des structures cognitives*. PUF.
- Ranshous, S. et al. (2015). Anomaly detection in dynamic networks: a survey. *WIREs Computational Statistics*, 7(3), 223–247.
- Rasmussen, P. et al. (2025). Zep: a temporal [[knowledge graph]] architecture for [[agent]] [[memory]]. arXiv:2501.13956.
- Seidman, S. B. (1983). Network structure and minimum [[degree]]. *Social Networks*, 5(3), 269–287.
- Steyvers, M. & Tenenbaum, J. B. (2005). The large-scale structure of semantic networks: statistical analyses and a [[model]] of semantic growth. *Cognitive Science*, 29(1), 41–78.
- Sumers, T. R., Yao, S., Narasimhan, K. & Griffiths, T. L. (2023). Cognitive architectures for language agents. arXiv:2309.02427.
- Thagard, P. (1992). *Conceptual Revolutions*. Princeton University Press.
- Tse, D. et al. (2007). Schemas and [[memory]] consolidation. *Science*, 316, 76–82.
- Tulving, E. (1972). Episodic and semantic [[memory]]. In E. Tulving & W. Donaldson (eds.), *Organization of [[Memory]]*, 381–403. Academic Press.
- van Kesteren, M. T. R., Ruiter, D. J., Fernández, G. & Henson, R. N. (2012). How schema and novelty augment [[memory]] formation. *Trends in Neurosciences*, 35(4), 211–219.
- Watts, D. J. & Strogatz, S. H. (1998). Collective dynamics of 'small-world' networks. *Nature*, 393, 440–442.
- Xu, W. et al. (2025). A-Mem: agentic [[memory]] for LLM agents. *NeurIPS 2025*. arXiv:2502.12110.
- Yang, C. et al. (2026). [[Graph]]-based [[agent]] [[memory]]: [[taxonomy]], techniques, and applications. arXiv:2602.05665.
- Zacks, J. M., Speer, N. K., Swallow, K. M., Braver, T. S. & Reynolds, J. R. (2007). Event [[perception]]: a mind-brain perspective. *Psychological Bulletin*, 133(2), 273–293.
