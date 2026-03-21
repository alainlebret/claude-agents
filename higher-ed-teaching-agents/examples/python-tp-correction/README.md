# Exemple — Correction TP Python (L3)

Cet exemple illustre le workflow `python-tp-correction-end-to-end` appliqué à la correction d'un TP de niveau L3 portant sur le parsing de logs en Python.

---

## Structure des fichiers

### Fichiers d'entrée (vous les fournissez)

| Fichier | Rôle |
|---|---|
| `mission.json` | Cahier des charges pédagogique : niveau, objectifs, carte des langues |
| `statement.md` | Énoncé du TP (déjà existant, soumis à correction) |
| `rubric.md` | Barème de correction (peut être généré par `rubric-builder`) |

### Fichiers produits par les skills Claude

| Fichier | Produit par | Langue | Description |
|---|---|---|---|
| `statement.en.md` | `language-and-terminology-governor` | EN | Version compagnon anglaise de l'énoncé |
| `rubric.en.md` | `language-and-terminology-governor` | EN | Version compagnon anglaise du barème |
| `evidence/` | `submission-evaluator` | FR | Preuves de notation par critère (fichiers par étudiant) |
| `scores.json` | `submission-evaluator` | — | Notes calculées par critère et note finale |
| `benchmark/` | `evaluation-and-quality-harness` | EN | Cas de benchmark pour mesurer la stabilité de la correction |

### Fichiers générés automatiquement par les outils Python

| Fichier | Outil | Description |
|---|---|---|
| `execution-plan.json` | `build_execution_plan.py` | Plan d'exécution : skills dans l'ordre, livrables attendus |
| `run-manifest.json` | `finalize_run.py` | Trace de run : skills utilisés, livrables produits, statut |
| `quality-report.json` | `check_quality_gate.py` | Résultat des vérifications de présence des livrables |
| `language-report.json` | `check_language_policy.py` | Résultat des vérifications de cohérence linguistique |

### Répertoire `runs/`

Chaque sous-répertoire `RUN-PYTHON-TP-CORRECTION-END-TO-END-<horodatage>/` est un run isolé contenant un snapshot de la mission, le log pas-à-pas (`step-log.jsonl`) et le rapport final (`final-report.md`).

---

## Reproduire ce workflow

```bash
# Depuis la racine du projet
python3 tools/validate_mission.py --mission examples/python-tp-correction/mission.json

python3 tools/run_workflow.py \
  --workflow python-tp-correction-end-to-end \
  --example examples/python-tp-correction \
  --simulate-run-dir
```

---

## Politique linguistique appliquée

| Artefact | Langue |
|---|---|
| Énoncé, barème, feedback, rapports | Français (FR) |
| Code Python, commentaires, tests, benchmark | Anglais (EN) |
| Versions compagnons (.en.md) | Anglais (EN) |

Définie dans `mission.json → artifact_language_map` (clé technique conservée pour compatibilité).

---

## Workflow utilisé

`python-tp-correction-end-to-end` — voir `workflows/python-tp-correction-end-to-end/`.

Chaîne de skills :
1. `pedagogical-mission-framer`
2. `rubric-builder`
3. `submission-evaluator`
4. `evaluation-and-quality-harness`
