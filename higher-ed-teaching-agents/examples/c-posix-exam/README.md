# Exemple — Examen machine C/POSIX (M1)

Cet exemple illustre le workflow `c-posix-exam-end-to-end` appliqué à un examen machine de niveau M1 portant sur la programmation système POSIX (multi-processus, pipes, journalisation).

---

## Structure des fichiers

### Fichiers d'entrée (vous les fournissez)

| Fichier | Rôle |
|---|---|
| `mission.json` | Cahier des charges pédagogique : niveau, durée, objectifs, contraintes, carte des langues |

### Fichiers produits par les skills Claude (vous les remplissez skill par skill)

| Fichier | Produit par | Langue | Description |
|---|---|---|---|
| `statement.md` | `exam-and-assessment-designer` | FR | Énoncé de l'examen destiné aux étudiants |
| `statement.en.md` | `language-and-terminology-governor` | EN | Version compagnon anglaise de l'énoncé |
| `rubric.md` | `rubric-builder` | FR | Barème de correction avec critères, points et règles |
| `rubric.en.md` | `language-and-terminology-governor` | EN | Version compagnon anglaise du barème |
| `reference/supervisor.c` | `reference-code-engineer` | EN | Solution de référence en C |
| `reference/Makefile` | `reference-code-engineer` | EN | Makefile de compilation |
| `reference/BUILD.md` | `reference-code-engineer` | EN | Instructions de build et d'exécution |
| `tests/test-matrix.md` | `test-and-oracle-builder` | EN | Matrice de cas de test avec critères de validation |

### Fichiers générés automatiquement par les outils Python

| Fichier | Outil | Description |
|---|---|---|
| `execution-plan.json` | `build_execution_plan.py` | Plan d'exécution : skills dans l'ordre, livrables attendus |
| `run-manifest.json` | `finalize_run.py` | Trace de run : skills utilisés, livrables produits, statut |
| `quality-report.json` | `check_quality_gate.py` | Résultat des vérifications de présence des livrables |
| `language-report.json` | `check_language_policy.py` | Résultat des vérifications de cohérence linguistique |

### Répertoire `runs/`

Chaque sous-répertoire `RUN-C-POSIX-EXAM-END-TO-END-<horodatage>/` est un run isolé créé par `simulate_multi_agent_run.py`. Il contient un snapshot de la mission, le log pas-à-pas (`step-log.jsonl`) et le rapport final (`final-report.md`).

---

## Reproduire ce workflow

```bash
# Depuis la racine du projet
python3 tools/validate_mission.py --mission examples/c-posix-exam/mission.json

python3 tools/run_workflow.py \
  --workflow c-posix-exam-end-to-end \
  --example examples/c-posix-exam \
  --simulate-run-dir
```

---

## Politique linguistique appliquée

| Artefact | Langue |
|---|---|
| Énoncé, barème, feedback | Français (FR) |
| Code C, Makefile, commentaires, tests | Anglais (EN) |
| Versions compagnons (.en.md) | Anglais (EN) |

Définie dans `mission.json → artifact_language_map` (clé technique conservée pour compatibilité).

---

## Workflow utilisé

`c-posix-exam-end-to-end` — voir `workflows/c-posix-exam-end-to-end/`.

Chaîne de skills :
1. `pedagogical-mission-framer`
2. `exam-and-assessment-designer`
3. `rubric-builder`
4. `reference-code-engineer`
5. `test-and-oracle-builder`
6. `scientific-and-pedagogical-auditor`
7. `evaluation-and-quality-harness`
