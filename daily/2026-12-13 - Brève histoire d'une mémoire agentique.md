
Depuis bientôt 2 ans, je travaille quotidiennement au polissage d'une mémoire, qui, au fil des jours, est passée du statut de simple appendice intellectuel à celui de partie intégrante, consubstantielle de mon travail quotidien. Ce travail équivaut par bien des aspects à celui de la tenue d'un journal. Un exercice qui, du jeune adolescent à la recherche d'un confident imaginaire au grand écrivain consignant ses pensées en vue d'un prochain *opus*, apparaitra comme quasi-universel. 

Quasi-universel et pourtant de plus en plus anachronique au vue de l'accélération du rythme de travail et de la production des connaissances. Garder un journal revient presque à porter un coup de couteau dans les rotatives déchainées de nos ordinateurs et, plus encore, de celles des monstres génératifs qui leur sont attachés : les *Large Language Models*. Les temporalités du journal et du travail sont devenues si éloignées les unes des autres qu'on les croirait venues de deux mondes différents, s'affrontant dans nos têtes. 

Car si le rythme de production de connaissances s'est accru dans des proportions inimaginables, le besoin de les tamiser pour en faire une mémoire durable est si fort qu'on ne peut tout simplement pas s'y soustraire. C'est précisément ce qui préside à une sensation bien désagréable quand un LLM produit des tonnes de connaissance que nous ne lisons pas. Le volume et la rapidité de production de connaissance ne cadre tout simplement pas avec le temps plus long qui est nécessaire à l'être humain pour tamiser, intégrer et s'accomoder de nouvelles connaissances. 

C'est pour résoudre cette incompatibilité que j'ai créé il y a 2 ans une mémoire agentique. Disposant de toutes les données possibles sur cette mémoire agentique, j'ai pensé qu'il pouvait être intéressant de retracer sa brève histoire. Car il est beaucoup d'initiatives aujourd'hui pour créer une forme de mémoire agentique mais moins de prises de recul sur la manière dont évolue une mémoire agentique, et des apprentissages que l'on peut en tirer. 

## 1. Il y a mémoire et mémoire 

Tout d'abord, je m'arrête sur ce que je définis comme étant une mémoire agentique. De prime abord, je tiens à dire qu'une mémoire agentique n'est **pas** un simple enregistrement de différents types de données, comme le suggère beaucoup d'entreprises qui vendent des infrastructures de mémoire. 

Une mémoire se distingue en bien des aspects d'une simple accumulation de données. Pensez au simple fait qu'une mémoire n'est en rien passive comme le sont les données. Au contraire la mémoire s'insinue dans nos actes et pensées quotidiennes, elle est un processus actif qui façonne autant ce que nous faisons qu'elle enregistre ce que nous avons fait. En ce sens, une base de données *ad hoc* ne peut constituer une mémoire en tant que telle. Pour être qualifiée de mémoire, il faut que ces données interviennent, activement, spontanément ici et là dans ce qui est fait. 

Très pragmatiquement, il faut donc que ces différents types de données interviennent dans l'[[action]] (*at run time*) pour être qualifiées de mémoire. Si vous travaillez sur [[Claude]], cette mémoire doit donc être appelées tout au long de vos conversations avec [[Claude]] : avant, pendant et après. 

#### 1.1 Charger le souvenir de vos conversations récentes avec un *[[hook]]*

Appeler la mémoire avant le début d'une conversation correspond au réflexe que nous avons tous de nous rappeler les dernières choses que nous avons faites en lien une activité. Une stricte équivalence de ce que nous appelons *faire le point*. 

[[Claude]] permet de faire le point par l'intermédiaire de *[[hook]]*, un petit mécanisme qui se déclenche automatiquement avant toute conversation avec un modèle et qui charge son contexte avec différents éléments. Dans mon cas j'ai décidé d'en avoir 2 : 
1. un premier qui charge les faits établis dans mes 3 dernières conversations avec [[Claude]]. Par exemple : "tel [[dashboard]] contient tel variable". A noter ici que ces faits impliquent forcément des concepts présents dans un glossaire que je maintiens. De cette manière, ces faits me sont forcément compréhensibles. Ce ne serait pas le cas si je laissais [[claude]] me faire un résumé de ce qu'il a fait lors de la dernière conversation et qui m'est grandement inaccessible. 
2. un deuxième qui m'affiche les définitions de ces concepts. Cela me permet surtout d'avoir en tête le vocabulaire précis à utiliser dans mes [[prompts]]. Une forme d'ancrage de vocabulaire si vous voulez. 
   
#### 1.2 Créer une base de souvenirs au moment où la conversation se fait 

Quand la conversation est lancée, une mécanique suit à la fois les [[prompts]], la réponse du LLM et tous les appels aux outils de l'[[agent harness]]. J'aime voir ces trois flux de données comme une translation mécanique (aucune équivalence ici !) de la "mémoire vraie" dont parle Bergson dans *Mémoire et vie* (1975) : 

> [!QUOTE] 
> Coextensive à la conscience, elle retient et aligne à la suite les uns des autres tous nos états au fur et à mesure qu'ils se produisent, laissant à chaque fait sa place et par conséquent lui marquant sa date, se mouvant bien réellement dans le passé définitif et non pas (...) dans un présent qui recommence sans cesse


Le schéma qui les décrit est foncièrement abstrait mais parfaitement représentatif de ce qui se trouve dans la mémoire : 

![[graph_schema.png]]

En premier lieu, se trouvent une suite de messages : les [[prompts]] et les réponses du modèle (*short-term [[memory]]*). Rien de plus, rien de moins, une suite de message. Ces messages déclenchent des formes de raisonnements (*[[reasoning]]*) dans lesquels un ensemble d'outils (*[[tools]]*) sont appelés. Ensemble ils forment des traces de raisonnements (*[[Reasoning]] [[memory]]*). Ces messages sont scrutées en [[permanence]] par le "passé", c'est à dire par l'ensemble de ce qui était déjà stocké. Le passé ici prend la forme d'entités (des noms communs, des concepts et des relations) qui forment une représentation du monde (on dit une *ontologie*) sous-jacente à toutes les opérations (long-term [[memory]]). Quand une entité est reconnue dans la suite de messages, une relation est créée entre ce message et l'entité en question. 

#### 1.3 Faire intervenir cette base de souvenirs au moment où la conversation se fait

J'ai précédemment décrit comment la conversation avec [[Claude]] est ingéré dans une base mémoire. Si je m'arrêtai là, il n'y aurait pas à proprement parler de mémoire mais seulement des archives (fort bien tenues certes !). Reste donc à faire le chemin inverse : partir du passé pour revenir au présent.

Ce chemin, je l'ai confié à une seconde mécanique qui, en complément de la première qui écrit les souvenirs, les fait remonter. Concrètement, quand j'envoie un message, avant que [[Claude]] ne le lise, un [[hook]] le soumet au passé, qui l'examine de deux manières :
1. par le nom. 
2. par le sens. 

Si un mot dans mon message est déjà présent dans le passé ou si le sens de mon message est proche d'un souvenir stocké, alors ils remontent dans le contexte de [[Claude]]. Le passé ressurgit sur le présent, qui à son tour rejoint le passé. 

Ainsi, avec cette double mécanique, on obtient réellement l'équivalent de notre mémoire. 


## 2. Les évolutions d'une mémoire agentique dans le temps 

Que peut-on apprendre d'une mémoire agentique ? Avec toute la mécanique décrite ci-dessus, on peut en apprendre beaucoup, en regardant particulièrement ce qui est appelé *long-term [[memory]]* dans la figure ci-dessous. En effet, par l'évolution des entités qui intègrent la mémoire, des nouveaux concepts qui deviennent à la fois souvenirs et bouts de contexte actif (encore d'après la double mécanique de la mémoire), on peut retracer une histoire ! 

Le vrai défi est ici d'arriver à trouver des signaux clairs dans une grande masse d'[[information]]. Un travail que nos cerveaux effectuent extrêmement bien quand les machines font avec beaucoup de difficultés (sans vouloir dévoiler la fin du film).

Mon hypothèse a été ici que les signaux à prendre en compte étaient la modification de la structure même de la mémoire agentique. La mémoire étant ici représentée sous la forme d'un graphe, il s'agissait donc de détecter quand l'architecture d'un graphe changeait de formes. Ceci n'est qu'une hypothèse (simplificatrice), mais qui a l'avantage de rendre visible l'histoire de la mémoire agentique. 

Une rapide revue de la littérature scientifique m'a permis de retenir 10 types de graphe qui peuvent signifier un changement dans l'état de la mémoire 

| Type de graphe                                                                      | Etat de mémoire associé                                                                             | Référence scientifique                 |
| ----------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------- | -------------------------------------- |
| Arbre, [[decision tree\|arbre de décision]], hiérarchie (DAG)                       | catégorise : un [[concept]] a une place, un parent ; proche d'une [[taxonomy\|taxonomie]]           | Thagard 1992                           |
| [[bipartite graph\|Biparti]], [[Multipartite graph\|multiparti]]                    | relie deux sortes d'objets : épisodes ↔ concepts, instances ↔ classes                               | —                                      |
| [[heterogeneous graph\|Hétérogène]], [[property graph model\|graphe de propriétés]] | relations par des liens *typés* permettant de savoir *comment* deux choses sont reliées entre elles | —                                      |
| Hypergraphe, complexe simplicial                                                    | un souvenir lie *n* autres souvenirs à la fois                                                      | Battiston et al. 2020                  |
| Multicouche                                                                         | plusieurs couches mémoires positionnées sur les mêmes nœuds                                         | Kivelä et al. 2014                     |
| Temporel                                                                            | mémoire épisodique, évènement par évènement                                                         | Holme & Saramäki 2012                  |
| Graphe aléatoire avec une composante géante                                         | des petits îlots de souvenirs concentrés sur un même continent                                      | Erdős & Rényi 1960                     |
| Petit monde                                                                         | multitudes de rappels associatifs rapides                                                           | Watts & Strogatz 1998                  |
| Modulaire ([[community detection\|communautés]])                                    | des domaines bien définis                                                                           | Newman 2006 ; Blondel et al. 2008      |
| Cœur–périphérie, k-cœurs                                                            | un noyau avec une connaissance coeur, une périphérie avec les connaissances en cours d'acquisition  | Borgatti & Everett 2000 ; Seidman 1983 |

Avec ces types en tête, j'ai pu retracer les moments précis où, dans l'histoire de la mémoire agentique, le type de graphe s'est modifiée. Ci-dessous le film qui la résume : 


![[histoire_graphe.mp4]]


En détail, voici les évènements marquants de cette histoire : 

1. Ajout de layers de structuration : initialement, la mémoire ne comportait que des souvenirs qui, au gré de leur contenu, pouvait être liés les uns aux autres, puis, le 23 février 2025, les souvenirs se sont vus ajoutés une nouvelle couche de structuration, en l'occurence des méta-données. Un exemple : il existait dans ma mémoire un [[concept]] d'"[[artificial neural network]]" qui ne comportait qu'une définition au début, et qui à ce moment s'est vu ajoindre un ensemble de propriétés comme le fait qu'il pouvait être affilié aux techniques de [[deep learning]]. Je rattache cette évolution à celle qui nous arrive régulièrement quand, par exemple, nous ajoutons une grille de lecture à quelque chose que nous savions déjà. Un exemple personnel : je n'avais jamais compris qu'un organigramme ou une hiérarchie était une famille de graphe, jusqu'à ce que je le lise dans un livre. A ce moment, le [[concept]] d'organigramme s'est vu adjoindre une autre grille de lecture. 
2. Multiplication des relations entre souvenirs : très vite également, les souvenirs n'étaient plus liés 1 à 1 ou 2 à 2 mais "*n* à *n*". Cet évènement marque tout simplement un saut de complexité (et de richesse dans le graphe)
3. Complexification de la filiation des souvenirs : là où un souvenir était souvent la conséquence d'un autre, la mémoire agentique s'est mise à trouver des filiations plurielles, créant ainsi des ponts entre des domaines de connaissances pourtant considérés comme distincts. Un exemple : l'entité "[[session]]", originellement conçue comme un évènement propre à un [[process]] (une "[[session]]" de travail), est aussi devenu une instantiation d'un contexte agentique (une [[session]] au sens d'une conversation avec un [[agent]] utilisant un contexte donné)
4. Emergence de *hubs* : inélucablement, des souvenirs sont devenus centraux et structurant pour la mémoire. Dans mon cas et sans surprise, c'est le [[concept]] de "[[Data]]" qui est devenu un des centres clés de la mémoire. 
5. Réduction de la complexité des relations : comme un mouvement inverse du deuxième évènements, certains endroits du graphe sont venus s'appauvrir en relations. Comme si la mémoire s'appauvrissait faute d'avoir été maintenue.
6. Division des *hubs* en communautés : comme mouvement inverse du quatrième évènement, certains hubs ont aussi fini par se dissoudre au profit de communautés de souvenirs de plus petites tailles 

## 3. Ce qu'une mémoire qui [[change]] de forme ajoute à un modèle qui n'en [[change]] pas

Des couches qui s'ajoutent, des liens qui se multiplient puis s'appauvrissent, des *hubs* qui émergent puis se divisent : en deux ans, ma mémoire agentique n'a pas seulement grossi, elle a plusieurs fois changé de forme. On pourrait n'y voir qu'une affaire d'architecture, intéressante pour qui aime les graphes. Mais cette mémoire intervient dans chacune de mes conversations avec [[Claude]]. Que se passe-t-il alors, de l'autre côté, pour le modèle qui la reçoit ?

Imaginons que je pose deux fois la même question à [[Claude]], à un an d'intervalle : « comment préparer cette [[session]] ? ». Le modèle est le même, les mots aussi. La première fois, le mot « [[session]] » fait remonter de ma mémoire ses voisins d'alors : un processus, une réunion de travail. La seconde, il ramène aussi un [[agent]], un contexte, une conversation. Le modèle n'a rien appris entre-temps, et pourtant il ne pense plus à la même chose.

C'est qu'un souvenir ne remonte jamais seul : il entraîne ses voisins. Quand la mémoire [[change]] de forme, ce ne sont donc pas seulement les souvenirs qui changent, mais les chemins qui y mènent. Un *hub* ramène un peu de tout. Divisé en communautés, il ramène un domaine précis. Un pont entre deux domaines fait surgir une idée que personne n'avait demandée.

Piaget distinguait l'*assimilation*, qui fait entrer du nouveau dans une structure existante, de l'*accommodation*, qui transforme cette structure. Un modèle de langage, tel qu'on l'utilise, sait assimiler : il accueille ce qu'on met dans son contexte, puis l'oublie, et ses paramètres restent intacts. La mémoire, elle, s'accommode. Sur les 41 changements notables relevés dans la mienne, 30 sont de cet ordre.

Voilà, je crois, ce qu'elle ajoute au modèle : non pas plus de connaissances, il en a déjà bien plus que moi, mais une **histoire**. Le modèle sait ce que les mots veulent dire en général. La mémoire lui apporte ce qu'ils sont devenus pour quelqu'un ! 

À une condition : qu'elle soit à la fois un système d'enregistrement (pour que cette histoire s'écrive) et un contexte dynamique, pour qu'elle s'immisce au bon moment, quand la conversation se fait.
