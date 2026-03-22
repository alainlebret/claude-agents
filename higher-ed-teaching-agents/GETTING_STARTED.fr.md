# Prise en main — Higher Ed Teaching Agents

> [English version](GETTING_STARTED.md)

Ce guide vous accompagne de l'installation jusqu'à votre premier examen généré, avec des explications sur ce qui se passe à chaque étape.

---

## Table des matières

1. [Prérequis](#1-prérequis)
2. [Installation](#2-installation)
3. [Votre première demande — pas à pas](#3-votre-première-demande--pas-à-pas)
4. [Comprendre les fichiers produits](#4-comprendre-les-fichiers-produits)
5. [Lire les rapports de validation](#5-lire-les-rapports-de-validation)
6. [Les 16 pipelines avec exemples de demandes](#6-les-16-pipelines-avec-exemples-de-demandes)
7. [Choisir le bon pipeline](#7-choisir-le-bon-pipeline)
8. [Lancer les outils de validation manuellement](#8-lancer-les-outils-de-validation-manuellement)
9. [Utiliser les exemples inclus](#9-utiliser-les-exemples-inclus)
10. [Dépannage](#10-dépannage)
11. [FAQ](#11-faq)

---

## 1. Prérequis

Vous avez besoin de deux outils installés avant de commencer.

### Claude Code

Claude Code est l'assistant IA d'Anthropic pour le terminal. Vérifiez s'il est installé :

```bash
claude --version
```

Si ce n'est pas le cas, suivez le [guide d'installation officiel](https://docs.anthropic.com/en/docs/claude-code/getting-started). Vous aurez besoin d'un compte Anthropic.

### Python 3

Vérifiez s'il est installé :

```bash
python3 --version
```

Toute version >= 3.9 convient. Aucun paquet à installer — les outils de validation n'utilisent que la bibliothèque standard.

---

## 2. Installation

### Étape 1 — Récupérer le projet

**Option A — cloner avec Git :**
```bash
git clone https://github.com/alainlebret/claude-agents.git
cd claude-agents/higher-ed-teaching-agents
```

**Option B — télécharger l'archive depuis GitHub, puis :**
```bash
mv ~/Downloads/higher-ed-teaching-agents ~/.claude/
```

Le projet peut se trouver n'importe où sur votre machine. `~/.claude/` est recommandé pour le garder hors de vos dossiers de cours.

### Étape 2 — Lancer le script d'installation (une seule fois)

```bash
cd ~/.claude/higher-ed-teaching-agents
bash install.sh
```

Ce script crée deux commandes dans Claude Code :
- `/enseignement` — interface française
- `/teaching` — interface anglaise (fonctionnalité identique)

Les deux commandes sont désormais disponibles dans **toutes vos sessions Claude Code, depuis n'importe quel dossier**. Vous n'avez plus jamais besoin de relancer le script d'installation, sauf si vous déplacez le projet.

> **Ce que fait le script concrètement :** il génère `~/.claude/commands/enseignement.md` (et `teaching.md`) avec le prompt de l'orchestrateur et le chemin absolu correct vers votre installation. Si vous déplacez le dossier du projet plus tard, relancez simplement `bash install.sh`.

### Vérifier l'installation

```bash
claude
```

Puis tapez `/enseignement` et appuyez sur Tab — la commande doit s'autocompléter. Tapez `/enseignement aide` pour que l'orchestrateur se présente.

---

## 3. Votre première demande — pas à pas

### Étape 1 — Créer un dossier de travail

Claude dépose tous les fichiers générés dans votre **dossier courant**. Créez un dossier dédié pour chaque cours ou examen :

```bash
mkdir -p ~/Documents/enseignement/examen-os-l3
cd ~/Documents/enseignement/examen-os-l3
```

### Étape 2 — Ouvrir Claude Code

```bash
claude
```

### Étape 3 — Formuler votre demande

```
/enseignement Crée un examen de niveau L3 sur les appels système POSIX.
Durée 2 heures. Les étudiants n'ont pas accès à Internet.
Langue : français avec versions compagnons en anglais.
```

**Ce qui se passe ensuite :**

1. Claude lit le prompt de l'orchestrateur (chargé depuis votre installation)
2. Il identifie le pipeline à exécuter (`create-exam`) et les compétences requises
3. S'il manque des informations (niveau, durée, public), Claude demande avant de continuer
4. Il exécute les compétences dans l'ordre : cadrer la mission --> concevoir l'examen --> construire le barème --> auditer --> valider
5. Les fichiers apparaissent dans votre dossier courant au fur et à mesure

L'ensemble du processus prend 2 à 5 minutes selon la complexité.

### Étape 4 — Examiner le résultat

```bash
ls -la
```

Vous devriez voir `mission.json`, `statement.md`, `rubric.md` et plusieurs autres fichiers. Ouvrez-les dans n'importe quel éditeur de texte ou visualiseur Markdown.

---

## 4. Comprendre les fichiers produits

Chaque pipeline produit un ensemble cohérent de fichiers. Voici leur rôle.

### Éléments principaux

| Fichier | Ce que c'est | Qui l'utilise |
|---|---|---|
| `mission.json` | La spécification pédagogique construite par Claude à partir de votre demande. Contient le niveau, la durée, les objectifs d'apprentissage, les contraintes. | Source de vérité pour tous les autres éléments |
| `statement.md` | Le sujet remis aux étudiants. Rédigé en français. | Étudiants |
| `statement.en.md` | Version anglaise du sujet. | Étudiants internationaux / collègues |
| `rubric.md` | Barème avec critères, pondération et règles de crédit partiel. En français. | Correcteurs |
| `rubric.en.md` | Version anglaise du barème. | Collègues internationaux |
| `teacher-notes.md` | Plan de correction, éléments de réponse, erreurs fréquentes à surveiller. | Enseignants uniquement |

### Éléments de code (examens machine et TP)

| Fichier | Ce que c'est |
|---|---|
| `reference/` | Solution de référence — code complet et compilable qui résout le problème de l'examen |
| `reference/Makefile` | Instructions de compilation de la solution de référence |
| `reference/BUILD.md` | Comment compiler et exécuter la solution de référence |
| `tests/test-matrix.md` | Plan de tests couvrant les cas nominaux, limites et d'erreur |
| `data/` | Jeux de données synthétiques (générés par `dataset-and-input-factory`) |

### Éléments de validation

| Fichier | Ce que c'est | Comment le lire |
|---|---|---|
| `quality-report.json` | Vérification programmatique : tous les fichiers attendus sont-ils présents et cohérents ? | Voir section 5 |
| `language-report.json` | Vérification de la politique de langue : les éléments sont-ils dans la bonne langue ? | Voir section 5 |
| `run-manifest.json` | Trace d'audit : quelles compétences ont été exécutées, quels éléments produits, quand | Pour la traçabilité |
| `execution-plan.json` | Le plan d'exécution des compétences suivi par Claude | Pour le débogage |

### Éléments de correction (pipelines d'évaluation)

| Fichier | Ce que c'est |
|---|---|
| `scores.json` | Notes finales par étudiant ou groupe |
| `evidence/` | Fichiers de preuves par étudiant justifiant chaque note |
| `feedback/` | Texte de retour personnalisé par étudiant (quand il est généré) |
| `benchmark-case.json` | Scénario de correction fixé pour vérifier la stabilité de la notation |
| `benchmark-report.json` | Résultats des exécutions de test de performance de la stabilité |

---

## 5. Lire les rapports de validation

Après chaque exécution, Claude vérifie automatiquement ce qu'elle a produit. Deux rapports sont générés.

### `quality-report.json`

Vérifie que tous les éléments attendus sont présents et cohérents entre eux.

```json
{
  "overall_status": "pass",
  "programmatic_checks": [
    { "id": "PC-ARTIFACTS", "status": "pass", "note": "All expected deliverables present." }
  ]
}
```

| `overall_status` | Signification | Que faire |
|---|---|---|
| `pass` | Tout est présent et cohérent | Rien — vous avez terminé |
| `review` | Un point nécessite une attention humaine | Lisez les champs `note` dans `programmatic_checks` |
| `fail` | Un problème bloquant a été détecté | Corrigez le problème et relancez le pipeline |

### `language-report.json`

Vérifie que les éléments sont dans la bonne langue (français pour le contenu pédagogique, anglais pour le code).

```json
{
  "overall_status": "pass",
  "checks": [
    { "artifact": "statement.md", "expected_language": "fr", "detected_language": "fr", "status": "pass" },
    { "artifact": "rubric.md",    "expected_language": "fr", "detected_language": "fr", "status": "pass" }
  ]
}
```

Remarque : certaines clés JSON restent en anglais (`artifact`, `artifact_language_map`, etc.) pour préserver la compatibilité des outils.

Le contrôle linguistique applique aussi une règle terminologique stricte sur les livrables français : certains anglicismes pédagogiques (par exemple `Rubric`, `Learning Outcomes`) déclenchent `status: "fail"` avec proposition de remplacement (`barème`, `objectifs d'apprentissage`).

Un `status: "review"` sur une vérification signifie que le détecteur de langue a trouvé un signal ambigu, mixte ou incohérent — ouvrez le fichier et vérifiez manuellement. Le détecteur utilise des marqueurs linguistiques distinctifs ; les fichiers courts peuvent retourner `"unknown"`, ce qui est classé en `"review"` (donc à vérifier).

---

## 6. Les 16 pipelines avec exemples de demandes

### Créer un examen

**Pipeline :** `create-exam`
Couvre tous les formats : écrit, machine, à emporter, oral.

```
/enseignement Crée un examen écrit L3 sur les arbres binaires et les tables de hachage.
Durée 2h. 3 questions : théorie, trace d'exécution, implémentation en C.
```

```
/enseignement Crée un examen M1 à emporter sur la programmation concurrente.
Les étudiants ont 48h. Individuel. Aucune bibliothèque externe.
```

---

### Examen machine C/POSIX (paquetage complet)

**Pipeline:** `c-posix-exam-end-to-end`
Produit un paquetage autonome : énoncé, barème, solution de référence, Makefile et suite de tests.

```
/enseignement Crée un examen machine C/POSIX sur la supervision de processus.
Niveau M1. 3h. Les étudiants implémentent un superviseur gérant des processus fils à l'aide de signaux et tubes.
```

---

### Examen machine C++ (paquetage complet)

**Pipeline :** `cpp-exam-end-to-end`
Produit un paquetage autonome C++ : énoncé, barème, solution de référence, CMake et suite de tests.

```
/enseignement Crée un examen machine C++17 sur l'ordonnancement de tâches.
Niveau M1. 3h. Les étudiants implémentent un ordonnanceur avec file de priorité, contraintes de sûreté mémoire et cas limites.
```

---

### Examen machine Java (paquetage complet)

**Pipeline :** `java-exam-end-to-end`
Produit un paquetage autonome Java : énoncé, barème, solution de référence, structure de compilation et matrice de tests.

```
/enseignement Crée un examen machine Java 21 sur la concurrence.
Niveau M1. 3h. Les étudiants implémentent un worker pool avec timeouts, gestion d'erreurs et tests reproductibles.
```

---

### Examen machine Rust (paquetage complet)

**Pipeline :** `rust-exam-end-to-end`
Produit un paquetage autonome Rust : énoncé, barème, solution de référence Cargo et matrice de tests.

```
/enseignement Crée un examen machine Rust sur le traitement de flux CSV.
Niveau M1. 3h. Les étudiants implémentent un agrégateur avec typage strict, gestion d'erreurs et performance mesurée.
```

---

### Corriger un TP Python (avec vérification de stabilité)

**Pipeline :** `python-tp-correction-end-to-end`
Pour corriger un TP existant — apportez votre `statement.md`, `rubric.md` et les copies étudiantes.

```
/enseignement Corrige les copies du TP Python dans ce dossier.
Utilise le barème "rubric.md" et le sujet "statement.md" déjà présents.
Lance un test de performance pour vérifier que la correction est stable.
```

---

### Créer un cours complet

**Pipeline :** `create-course`
Génère un plan de cours, des notes de séance, des TP, un projet et une évaluation sommative.

```
/enseignement Crée un cours L2 sur les structures de données : listes chaînées, arbres, tables de hachage.
12 séances de cours de 1h30, 6 séances de TP de 3h, un projet de semestre.
Prérequis : bases de Python.
```

---

### Concevoir un TP

**Pipeline :** `create-tp`
Produit le sujet du TP, des données de test synthétiques, la solution de référence, l'oracle de correction et le barème.

```
/enseignement Conçois un TP L3 sur les fonctions SQL.
Durée 3h. PostgreSQL. Travail individuel.
Fournis des jeux de données réalistes et une correction automatisée.
```

```
/enseignement Crée un TP M1 de 4h sur les threads POSIX et les mutex.
Inclure des données d'entrée aux cas limites, une solution de référence et une matrice de tests.
```

---

### Remanier un cours existant

**Pipeline :** `redesign-existing-course`
Audite vos supports existants et produit une critique structurée ainsi qu'une version révisée.

```
/enseignement Audite et remanie le cours Réseaux L3 joint.
Problèmes principaux : progression trop rapide en semaines 3-4,
erreurs dans la section sur les sockets, charge de travail excessive.
```

---

### Évaluer un projet étudiant

**Pipeline :** `evaluate-project`
Correction basée sur les preuves pour les projets à jalons ou les projets de fin d'études.

```
/enseignement Corrige les projets OS M1 dans ce dossier.
Chaque groupe a soumis un "tar.gz". Le barème "rubric.md" est déjà ici.
Applique la règle de non-double-pénalité.
```

---

### Corriger un lot de copies

**Pipeline :** `evaluate-submissions`
Pour les devoirs, TP ou mini-projets — pas seulement les examens machine.

```
/enseignement Corrige les devoirs Python dans "submissions/".
Utilise le barème "rubric.md" ici. Produis un "scores.json" et un retour par étudiant.
```

---

### Concevoir un programme de formation professionnelle

**Pipeline :** `reskilling-program-design`
Adapte un contenu académique pour des apprenants adultes, la formation continue ou les reconversions.

```
/enseignement Conçois un bootcamp professionnel de 5 jours sur Python pour ingénieurs "données".
Cible : développeurs juniors en reconversion depuis Java. Mixe cours et TP pratiques.
Accent sur l'outillage concret (pandas, SQL, APIs REST).
```

---

### Créer des figures pédagogiques

**Pipeline :** `create-figures`
Détecte les figures nécessaires et les génère en SVG, TikZ, PlantUML ou ASCII.

```
/enseignement Génère les figures nécessaires pour le cours sur la gestion mémoire.
Inclure : schéma de l'espace d'adressage virtuel, parcours de la table de pages, flux TLB hit/miss.
Format : TikZ (pour diapositives LaTeX/Beamer).
```

---

### Valider un examen avant distribution

**Pipeline :** `validate-exam-production`
Porte qualité finale — lancez ceci avant de remettre l'examen aux étudiants.

```
/enseignement Valide ce paquetage d'examen avant que je le distribue.
Vérifie l'énoncé, le barème et la solution de référence pour détecter erreurs et incohérences.
```

---

### Valider un cours avant publication

**Pipeline :** `validate-course-production`
Porte qualité finale — lancez ceci avant de publier les supports de cours.

```
/enseignement Valide ce paquetage de cours avant que je le mette en ligne sur Moodle.
Vérifie la charge de travail, l'alignement avec les objectifs et la cohérence linguistique.
```

---

### Tester la stabilité de la correction

**Pipeline :** `benchmark-correction-stability`
Vérifie que la correction automatisée produit les mêmes notes sur plusieurs exécutions.

```
/enseignement Lance un test de performance de stabilité sur la configuration de correction de ce dossier.
Utilise le "benchmark-case.json". Accepte un delta de note maximum de 1 point.
```

---

## 7. Choisir le bon pipeline

```
Vous créez quelque chose de nouveau ?
├── Un examen                            --> create-exam (générique)
│                                          ou c-posix-exam-end-to-end (C/POSIX)
│                                          ou cpp-exam-end-to-end (C++)
│                                          ou java-exam-end-to-end (Java)
│                                          ou rust-exam-end-to-end (Rust)
├── Un TP                                --> create-tp
├── Un cours complet                     --> create-course
├── Un projet de semestre                --> create-course (inclut le projet)
├── Un programme de formation pro        --> reskilling-program-design
└── Des figures / schémas uniquement     --> create-figures

Vous évaluez des travaux étudiants ?
├── Des copies de TP                     --> evaluate-submissions
│                                          ou python-tp-correction-end-to-end (Python)
└── Des projets à jalons                 --> evaluate-project

Vous améliorez un contenu existant ?
└── Audit et réécriture de cours         --> redesign-existing-course

Vous validez avant de publier ?
├── Un examen                            --> validate-exam-production
├── Un cours                             --> validate-course-production
└── La stabilité de la correction        --> benchmark-correction-stability
```

---

## 8. Lancer les outils de validation manuellement

Les 11 outils Python du dossier `tools/` peuvent être lancés indépendamment pour déboguer ou scripter.

### Valider un `mission.json`

```bash
python3 ~/.claude/higher-ed-teaching-agents/tools/validate_mission.py \
  --mission ./mission.json
```

### Valider tout autre élément

L'outil `validate_artifact.py` vérifie les schémas de `workflow-spec.json`, `execution-plan.json`, `run-manifest.json` et `quality-report.json`, en contrôlant notamment que toutes les compétences référencées existent bien dans le projet.

```bash
# Détection automatique du type à partir du nom de fichier
python3 ~/.claude/higher-ed-teaching-agents/tools/validate_artifact.py \
  --file ./quality-report.json

# Type explicite + sauvegarde du rapport
python3 ~/.claude/higher-ed-teaching-agents/tools/validate_artifact.py \
  --file ./run-manifest.json \
  --type run-manifest \
  --output ./rapport-validation.json
```

### Lancer un pipeline complet manuellement (sans Claude)

Utile pour l'intégration continue ou les scripts :

```bash
python3 ~/.claude/higher-ed-teaching-agents/tools/run_workflow.py \
  --workflow create-exam \
  --example ~/Documents/enseignement/mon-examen \
  --simulate-run-dir
```

Ce pipeline complet exécute : validation de la mission --> validation de la spécification du pipeline --> plan d'exécution --> porte qualité --> vérification de langue --> finalisation.
Avec `--simulate-run-dir`, il ajoute ensuite : simulation du run --> rapport final.

### Référence des outils

| Outil | Ce qu'il fait |
|---|---|
| `validate_mission.py` | Vérification pré-vol du `mission.json` |
| `validate_artifact.py` | Vérification de schéma pour workflow-spec, execution-plan, run-manifest, quality-report |
| `build_execution_plan.py` | Génère `execution-plan.json` à partir d'une spécification de pipeline et d'une mission |
| `finalize_run.py` | Génère `run-manifest.json` à partir de ce qui a été produit |
| `check_quality_gate.py` | Vérifie la présence et la cohérence des éléments |
| `check_language_policy.py` | Vérifie la conformité à la politique de langue |
| `simulate_multi_agent_run.py` | Crée un dossier d'exécution isolé avec journaux |
| `render_final_report.py` | Génère un `final-report.md` lisible à partir d'un dossier d'exécution |
| `route_workflow.py` | Score et sélectionne le meilleur pipeline pour une demande en texte libre ; émet `routing-decision.json` |
| `check_academic_integrity.py` | Analyse de similarité multi-signal entre copies étudiantes ; émet un rapport de clusters |
| `run_workflow.py` | Orchestre tous les outils ci-dessus en une seule commande |

`run_workflow.py` accepte `--request "votre demande en texte libre"` ou `--request-file demande.txt` pour invoquer `route_workflow.py` automatiquement et sélectionner le bon pipeline avant de l'exécuter.

---

## 9. Utiliser les exemples inclus

Le projet est livré avec 10 exemples :
- 5 exemples complets et exécutables (liés à un pipeline exécutable)
- 5 exemples illustratifs (partiels, pour inspirer la structuration)

Les exemples complets sont la meilleure façon de comprendre à quoi ressemble un paquetage finalisé.

### `examples/c-posix-exam`

Un examen machine C/POSIX complet de niveau M1 sur la supervision de processus :
- `mission.json` — spécification pédagogique
- `statement.md` / `statement.en.md` — sujet bilingue
- `rubric.md` / `rubric.en.md` — barème bilingue
- `reference/` — solution de référence en C avec Makefile
- `tests/` — matrice de tests
- `runs/` — trois traces d'exécutions horodatées montrant ce que produit le pipeline

**Le lancer vous-même :**
```bash
cd ~/.claude/higher-ed-teaching-agents/examples/c-posix-exam
bash run_example.sh
```

### `examples/python-tp-correction`

Une exécution complète de correction d'un TP Python L3 avec fichiers de preuves et test de performance.

**Le lancer vous-même :**
```bash
cd ~/.claude/higher-ed-teaching-agents/examples/python-tp-correction
python3 ../../tools/run_workflow.py \
  --workflow python-tp-correction-end-to-end \
  --example . \
  --simulate-run-dir
```

### `examples/cpp-exam`

Un examen machine C++ complet avec solution de référence (`reference/CMakeLists.txt`) et matrice de tests.

**Le lancer vous-même :**
```bash
cd ~/.claude/higher-ed-teaching-agents/examples/cpp-exam
python3 ../../tools/run_workflow.py \
  --workflow cpp-exam-end-to-end \
  --example . \
  --simulate-run-dir
```

### `examples/java-exam`

Un examen machine Java complet avec solution de référence et matrice de tests.

**Le lancer vous-même :**
```bash
cd ~/.claude/higher-ed-teaching-agents/examples/java-exam
python3 ../../tools/run_workflow.py \
  --workflow java-exam-end-to-end \
  --example . \
  --simulate-run-dir
```

### `examples/rust-exam`

Un examen machine Rust complet avec projet Cargo de référence et matrice de tests.

**Le lancer vous-même :**
```bash
cd ~/.claude/higher-ed-teaching-agents/examples/rust-exam
python3 ../../tools/run_workflow.py \
  --workflow rust-exam-end-to-end \
  --example . \
  --simulate-run-dir
```

### Exemples illustratifs (non exécutables de bout en bout)

- `examples/python-course`
- `examples/java-project`
- `examples/cybersecurity-project`
- `examples/embedded-systems-lab`
- `examples/sql-lab`

### Utiliser un exemple comme point de départ

Copiez un exemple dans votre dossier de travail et adaptez le `mission.json` :

```bash
cp -r ~/.claude/higher-ed-teaching-agents/examples/c-posix-exam ~/Documents/enseignement/mon-examen
cd ~/Documents/enseignement/mon-examen
# Modifiez mission.json pour qu'il corresponde à votre sujet réel
claude
/enseignement J'ai adapté le mission.json — régénère tous les livrables pour ce nouveau sujet d'examen.
```

---

## 10. Dépannage

### La commande `/enseignement` n'est pas trouvée

Relancez le script d'installation :
```bash
cd ~/.claude/higher-ed-teaching-agents
bash install.sh
```
Puis redémarrez Claude Code.

### Claude demande des informations que j'ai déjà fournies

Incluez tous les détails clés dans votre premier message : niveau, durée, sujet, format, contraintes. Exemple de demande complète :

```
/enseignement Crée un examen machine M1 sur les signaux et tubes POSIX.
Durée 3h. Langue : français avec version anglaise compagnon.
Les étudiants peuvent utiliser les pages "man" mais pas Internet. Individuel.
```

### `run_workflow.py` échoue avec "Missing workflow spec"

Le pipeline que vous avez nommé n'a pas de `workflow-spec.json`. Vérifiez les pipelines disponibles :
```bash
ls ~/.claude/higher-ed-teaching-agents/workflows/
```

### `validate_mission.py` signale des erreurs

Lisez les messages d'erreur — ils sont précis. Problèmes courants :

| Erreur | Correction |
|---|---|
| `Required field 'level' is missing` | Ajoutez `"level": "L3"` (ou M1, M2, etc.) dans `mission.json` |
| `learning_outcomes is empty` | Ajoutez au moins un objectif d'apprentissage observable |
| `'evaluation_mode' is not a standard value` | Utilisez l'un de : `machine exam`, `written exam`, `tp`, `project`, `oral`, `take-home`, `quiz` |
| `Vague verb in learning_outcomes` | Remplacez "comprendre" par "implémenter", "configurer", "analyser", etc. |

### Le rapport qualité affiche `"status": "review"`

Ouvrez `quality-report.json` et lisez le champ `note` de chaque vérification. La cause la plus fréquente est un élément manquant — Claude n'a peut-être pas produit un fichier attendu. Demandez à Claude de régénérer l'élément manquant :

```
/enseignement Le rapport qualité indique que "quality-report.json" est absent. Génère-le.
```

### Le rapport de langue affiche `"status": "review"`

Ouvrez `language-report.json` pour identifier quel élément a déclenché l'avertissement, puis ouvrez ce fichier et vérifiez manuellement. Le détecteur est heuristique : un `"detected_language": "unknown"` sur un fichier court déclenche `"review"` par prudence.

### Le rapport de langue affiche `"status": "fail"`

Un terme interdit a été détecté dans un livrable attendu en français (ex. `Rubric`, `Learning Outcomes`). Remplacez ces termes par leurs équivalents français (`barème`, `objectifs d'apprentissage`), puis relancez.

### Les fichiers ont été générés dans le mauvais dossier

Faites toujours un `cd` dans votre dossier de travail **avant** de lancer `claude`. Claude dépose les fichiers dans le dossier courant.

---

## 11. FAQ

**Dois-je comprendre les compétences et les pipelines pour utiliser cet outil ?**
Non. Utilisez simplement `/enseignement` avec une description en langage naturel. L'orchestrateur choisit automatiquement le bon pipeline. Les détails des compétences et des pipelines sont destinés aux contributeurs et aux utilisateurs avancés.

**Puis-je personnaliser les sorties — par exemple changer l'échelle de notation ?**
Oui — modifiez `mission.json` avant ou pendant l'exécution et redemandez à Claude de régénérer des éléments spécifiques. Le fichier mission est la source de vérité ; le modifier se propage à tout le reste.

**Puis-je utiliser cet outil uniquement en anglais ?**
La politique par défaut est le français pour les contenus pédagogiques et l'anglais pour le code. Vous pouvez remplacer cela en précisant la langue explicitement dans votre demande :
```
/enseignement Create an English-only L3 exam on networking. No French version needed.
```

**Et si je veux n'exécuter qu'une partie d'un pipeline — juste le barème, par exemple ?**
Demandez directement à Claude :
```
/enseignement J'ai déjà un "statement.md". Construis-moi seulement le barème correspondant.
```
L'orchestrateur invoquera uniquement `rubric-builder` sans lancer le pipeline complet.

**Puis-je utiliser les outils sans Claude Code — dans un pipeline CI par exemple ?**
Oui. `run_workflow.py` pilote l'intégralité du pipeline de validation Python sans Claude. Il valide la mission, valide la spécification de pipeline, construit le plan d'exécution, vérifie la qualité, vérifie la langue, puis finalise le manifeste d'exécution — entièrement en ligne de commande. Avec `--simulate-run-dir`, il génère aussi un rapport final lisible.

**Qu'est-ce que `mission.json` et dois-je le modifier ?**
`mission.json` est la spécification pédagogique que Claude construit à partir de votre demande. Il contient le niveau, la durée, les objectifs d'apprentissage, les contraintes et les paramètres de langue. Claude le lit avant de générer tout élément. Vous pouvez le modifier pour affiner les paramètres, puis demander à Claude de régénérer son travail.

**D'où viennent les runs dans `runs/` ?**
Chaque invocation de `run_workflow.py` avec `--simulate-run-dir` crée un répertoire horodaté isolé `runs/RUN-<WORKFLOW>-<TIMESTAMP>-<UUID>/` contenant un instantané complet de ce qui a été produit et le journal complet des étapes. C'est pour la traçabilité et l'audit — vous pouvez toujours reconstituer ce qui s'est passé.

**J'ai déplacé le dossier du projet. Dois-je réinstaller ?**
Oui — lancez `bash install.sh` depuis le nouvel emplacement. Le script intègre le chemin absolu.

---

## Pour aller plus loin

- **Voir des exemples complets** --> [`examples/c-posix-exam/`](examples/c-posix-exam/), [`examples/python-tp-correction/`](examples/python-tp-correction/), [`examples/cpp-exam/`](examples/cpp-exam/), [`examples/java-exam/`](examples/java-exam/), [`examples/rust-exam/`](examples/rust-exam/)
- **Parcourir les compétences disponibles** --> [`skills/`](skills/) — chacune a un `SKILL.md` décrivant ce qu'elle fait
- **Parcourir les pipelines disponibles** --> [`workflows/`](workflows/) — chacun a un `WORKFLOW.md` et un `workflow-spec.json`
- **Comprendre les politiques de gouvernance** --> [`shared/`](shared/)
