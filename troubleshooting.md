# Troubleshooting

## 2026-07-18 — Daily note « effacée » + Obsidian refuse de push (« no upstream branch »)

### Symptômes

- La daily note `daily/2026-07-16 - Knowledge lines.md` a disparu du vault (à sa place, un fichier `2026-07-16.md` d'1 octet).
- Obsidian-git affichait une erreur du type « impossible de set up une upstream branch » vers GitHub.

### Cause racine

Le repo était **bloqué au milieu d'un rebase interactif** : obsidian-git avait lancé un `pull --rebase` qui ne s'est jamais terminé (commit intermédiaire en attente). Conséquences :

1. Git était en **detached HEAD** (« no branch, rebasing main ») → d'où le message trompeur sur l'upstream : la branche `main` avait bien son upstream, mais HEAD n'était sur aucune branche.
2. Pendant un rebase, le disque reflète un commit intermédiaire — ici un commit où la note n'existait pas encore → le fichier semblait « effacé ».
3. Obsidian-git a continué à commiter pendant le rebase (commit orphelin en detached HEAD), aggravant la confusion.

### Diagnostic

```bash
git status -sb        # → "## HEAD (no branch)" = detached HEAD
git status | head     # → "interactive rebase in progress; onto <sha>"
git branch -vv        # → "* (no branch, rebasing main)"
```

Pour retrouver un fichier disparu, chercher dans l'historique (les backups auto d'obsidian-git sont des points de restauration) :

```bash
git log --all --diff-filter=ACDMR --name-only --since="<date>" | grep -i "<nom du fichier>"
git show <sha>:"daily/<fichier>.md" > "daily/<fichier>.md"   # restaurer
```

### Résolution appliquée

1. Restauré la note depuis le dernier commit de backup : `git show e8815c3:"daily/2026-07-16 - Knowledge lines.md" > ...`
2. Vérifié que le commit orphelin du rebase ne contenait que des stats auto-générées (sauvegardées par précaution).
3. `git rebase --abort` → retour propre sur `main`.
4. Constaté que `origin/main` contenait déjà tout le contenu (note incluse) : les commits locaux « ahead » n'avaient rien d'unique (`git diff main origin/main` = stats uniquement).
5. `git reset --hard origin/main` → branche alignée, plus d'erreur d'upstream.

### Prévention

- Dans les réglages d'obsidian-git, préférer la stratégie de pull **« merge »** plutôt que « rebase » : un merge qui échoue laisse la branche intacte ; un rebase qui échoue laisse le repo en état intermédiaire (detached HEAD) que le plugin gère mal.
- Au moindre symptôme bizarre (fichiers qui disparaissent, erreurs d'upstream), lancer `git status` en terminal : la mention « rebasing » dit tout. Ne pas laisser un rebase traîner.
- Activer le plugin core **File Recovery** d'Obsidian comme second filet de sécurité (snapshots locaux indépendants de git).

## 2026-12-12 — Le logic gate ne démarre plus : `.venv-gate/bin/python` introuvable

### Symptômes

- `.venv-gate/bin/python scripts/test_gate.py` → `no such file or directory: .venv-gate/bin/python`, alors que le fichier apparaît dans `ls`.

### Cause racine

Un venv ne copie pas l'interpréteur : `.venv-gate/bin/python` est un lien vers `python3.13`, qui pointe à son tour vers le Python d'origine (`home = /Library/Frameworks/Python.framework/Versions/3.13/bin` dans `pyvenv.cfg`). Ce Python « Framework » 3.13 a été désinstallé (il ne reste que 3.11), donc le lien est cassé. Les hooks du gate (`scripts/hooks/kg-gate.py`) en dépendent.

### Résolution appliquée

```bash
python3 -m venv --clear .venv-gate          # python3 = pyenv 3.13.1
.venv-gate/bin/pip install --no-deps -r requirements-gate.txt
.venv-gate/bin/python scripts/test_gate.py  # 17 tests OK
```

### Prévention

- Après une mise à jour ou une désinstallation de Python, vérifier `head -1 .venv-gate/pyvenv.cfg` : si le chemin `home` n'existe plus, recréer le venv avec la commande ci-dessus (~10 s).
- Sur un second Mac (2026-12-15) : `.venv-gate` arrive par iCloud sans ses liens `bin/python` et avec les chemins de l'autre machine (`FileNotFoundError` dans le hook Stop). Un venv ne se synchronise pas : créer celui de la machine hors du vault, le hook et `kg_mcp.py` le cherchent là en premier.
  `uv venv ~/.local/share/kg-gate --python 3.13 && uv pip install --no-deps -p ~/.local/share/kg-gate/bin/python -r requirements-gate.txt`

## 2026-12-12 — `smart_ylim()` plantait sur les plages inférieures à 1

### Cause et correctif

`step = 10 ** int(f"{span:.0e}".split("e+")[-1])` suppose un exposant positif ; pour une plage comme 0,42–0,61 le format donne `2e-01` et `int("2e-01")` lève une erreur. Le découpage se fait désormais sur `"e"` (l'exposant signé), ce qui donne le même résultat pour les plages ≥ 1. La fonction est aussi remontée au niveau du module dans `scripts/count_richness.py` pour être réutilisée (`scripts/memory_events.py`).
