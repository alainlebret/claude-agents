# Higher Ed Teaching Agents

> [English version](README.md)

Une boîte à outils IA pour les enseignants en informatique. Décrivez ce dont vous avez besoin — un examen, un TP, un cours, une session de correction — et Claude génère pour vous des livrables pédagogiques complets et validés.

---

## Quel problème cela résout-il ?

Rédiger un examen rigoureux prend des heures : concevoir les questions, construire le barème, écrire le corrigé, préparer la suite de tests, vérifier la cohérence de l'ensemble. Ce projet automatise une séquence de ce type. Vous décrivez votre intention pédagogique ; Claude fait le reste et valide le résultat avant de vous le remettre.

---

## Ce que vous obtenez

Une seule commande `/enseignement` dans Claude Code qui pilote 28 agents spécialisés à travers 16 pipelines :

| Vous dites | Claude produit |
|---|---|
| "Crée un examen L3 sur les appels système POSIX, 2h" | Énoncé, barème, corrigé, solution de référence, tests, rapport qualité |
| "Conçois un TP Python sur le parsing de logs, 3 semaines" | Sujet, jeux de données, solution de référence, oracle de correction, barème |
| "Corrige ces copies d'étudiants" | Fichiers de preuves par étudiant, notes, audit d'équité |
| "Vérifie ces copies pour le plagiat" | Clusters de similarité, preuves forensiques par paire, garde-fou sans pénalité automatique |
| "Génère un retour personnalisé pour chaque étudiant" | Commentaires adaptatifs par étudiant calibrés sur la note et les erreurs |
| "Exporte cet examen vers Moodle" | Paquetage compatible LMS prêt à importer |
| "Crée un cours de programmation système Unix complet, niveau M1, 30h" | Plan de cours, notes de séance, TP, projet, examen, barèmes |
| "Remanie ce vieux cours — voici les problèmes" | Rapport d'audit, contenu révisé, barèmes mis à jour |

Tous les éléments sont automatiquement validés en cohérence, politique de langue et complétude.

---

## Prérequis et tests

- **[Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview)** — l'assistant IA d'Anthropic pour le terminal (`claude --version` pour vérifier)
- **Python 3** — bibliothèque standard uniquement, aucune installation `pip` requise

> Si vous n'avez pas encore Claude Code, consultez le [guide d'installation](https://docs.anthropic.com/en/docs/claude-code/getting-started).

Pour exécuter la suite de tests (nécessite `pytest`) :

```bash
cd higher-ed-teaching-agents
pip install pytest
python3 -m pytest tests/ -v
```

---

## Démarrage rapide (5 minutes)

```bash
# 1. Cloner le projet
git clone https://github.com/alainlebret/claude-agents.git
cd claude-agents/higher-ed-teaching-agents

# 2. Installer la commande /enseignement (une seule fois)
bash install.sh

# 3. Créer un dossier de travail pour votre cours ou examen
mkdir -p ~/Documents/enseignement/mon-premier-examen
cd ~/Documents/enseignement/mon-premier-examen

# 4. Ouvrir Claude Code
claude
```

Puis saisissez :

```
/enseignement Crée un examen de niveau L3 sur les appels système POSIX.
Durée 2h. Les étudiants n'ont pas accès à Internet.
```

Claude posera des questions de clarification si nécessaire, puis génèrera tous les fichiers dans votre dossier courant.

**Guide complet pas à pas avec dépannage et exemples --> [GETTING_STARTED.fr.md](GETTING_STARTED.fr.md)**

---

## Ce qui est généré

```
mon-premier-examen/
├── mission.json          # Spécification pédagogique (source de vérité)
├── statement.md          # Sujet remis aux étudiants (français)
├── statement.en.md       # Version anglaise
├── rubric.md             # Barème de correction (français)
├── rubric.en.md          # Version anglaise
├── teacher-notes.md      # Plan de correction
├── reference/            # Solution de référence et fichiers de compilation
│   ├── solution.c
│   └── Makefile
├── tests/                # Suite de tests automatisés
│   └── test-matrix.md
├── quality-report.json   # Validation de cohérence (pass / review / fail)
├── language-report.json  # Vérification de la politique de langue
└── run-manifest.json     # Trace d'exécution pour la reproductibilité
```

---

## Les 16 pipelines

| Pipeline | Ce qu'il fait | Automatisé |
|---|---|---|
| `create-exam` | Examen générique pour tout format (écrit, machine, oral, à emporter) | o |
| `java-exam-end-to-end` | Examen machine Java complet avec portes de compilation/exécution | o |
| `rust-exam-end-to-end` | Examen machine Rust complet avec portes de qualité Cargo build/test | o |
| `cpp-exam-end-to-end` | Examen machine C++ complet avec solution de référence CMake et tests | o |
| `c-posix-exam-end-to-end` | Examen machine C/POSIX complet avec corrigé et suite de tests | o |
| `python-tp-correction-end-to-end` | Correction d'un TP Python avec fichiers de preuves et test de performance de stabilité | o |
| `create-course` | Cours complet : plan, notes de séance, TP, projet, évaluations | o |
| `create-tp` | Séance de TP avec jeux de données, solution de référence et oracle | o |
| `redesign-existing-course` | Audit et réécriture d'un cours existant | o |
| `evaluate-project` | Correction de projets à jalons selon un protocole basé sur les preuves | o |
| `evaluate-submissions` | Correction d'un lot de copies étudiantes | o |
| `reskilling-program-design` | Adapter un contenu pour des apprenants adultes ou une formation professionnelle | o |
| `create-figures` | Générer des figures pédagogiques (SVG, TikZ, PlantUML, ASCII) | o |
| `validate-exam-production` | Porte qualité finale avant distribution de l'examen | o |
| `validate-course-production` | Porte qualité finale avant publication du cours | o |
| `benchmark-correction-stability` | Tester la stabilité de la correction sur plusieurs exécutions | o |

---

## Utilisation de la langue

| Élément | Langue |
|---|---|
| Énoncés, barèmes, cours, retours | **Français** |
| Code source, commentaires, tests | **Anglais** |
| Versions compagnons (`.en.md`) | **Anglais** |

Appliquée automatiquement. Le public principal est francophone ; tous les éléments de code sont en anglais pour la réutilisation internationale.

---

## Niveaux académiques supportés

| Code | Correspond à |
|---|---|
| `L1` | Première année de licence |
| `L2` | Deuxième année de licence |
| `L3` | Troisième année de licence / 1ère année d'école d'ingénieurs |
| `M1` | Première année de master / 2ème année d'école d'ingénieurs |
| `M2` | Deuxième année de master / 3ème année d'école d'ingénieurs |
| `professional` | Formation continue / reconversion professionnelle |

---

## Structure du projet

```
higher-ed-teaching-agents/
├── orchestrator/          # Compétence d'entrée chargée par /enseignement
├── skills/                # 28 compétences Claude spécialisées (un SKILL.md chacune)
├── workflows/             # 16 pipelines (WORKFLOW.md + workflow-spec.json chacun)
├── shared/                # Politiques partagées : langue, barème, qualité, reproductibilité
├── tools/                 # 11 outils locaux d'orchestration/validation (aucune dépendance externe)
├── tests/                 # Suite de tests automatisés (305 tests : unitaires + intégration)
├── examples/              # 5 exemples complets + 5 exemples illustratifs
├── install.sh             # Installe les commandes /enseignement et /teaching
├── GETTING_STARTED.fr.md  # Guide débutant (français)
└── GETTING_STARTED.md     # Guide débutant (anglais)
```

---

## État actuel

Ce dépôt est en construction active et actuellement en bêta publique.
Les PR externes ne sont pas encore acceptées.
L'ouverture au signalement d'issues pourra être activée plus tard, une fois la structure stabilisée.

---

## Licence

MIT — voir [LICENSE](LICENSE).
