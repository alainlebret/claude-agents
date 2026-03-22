# Benchmark de stabilité — python-tp-correction

## Ce que mesure ce benchmark

Le benchmark évalue la **stabilité de la correction assistée par IA** en soumettant les mêmes copies (fixes, versionnées dans `submissions/`) à plusieurs sessions de correction indépendantes et en calculant :

- **max_score_delta** : écart maximal de note entre les passages, par rapport à la note de référence du passage 1 ;
- **ranking_inversions** : nombre de passages où le classement diffère du classement de référence.

## Résultat publié (`benchmark-report.json`)

| Métrique | Valeur | Seuil |
|---|---|---|
| Passages effectués | 3 | ≥ 3 |
| Écart note max | 1 pt / 20 | ≤ 2 |
| Inversions de classement | 0 | 0 |
| **Statut** | **PASS** | — |

Les scores ont été produits par trois évaluations indépendantes de Claude Sonnet 4.6 sur les soumissions figées dans `../submissions/`.

## Reproduire le benchmark

```bash
# 1. Lancer une nouvelle correction (session Claude distincte recommandée)
#    → sauvegarder les notes produites dans benchmark/scores/run-N.json
#    Format attendu : { "student-01": 18, "student-02": 10, "student-03": 3 }

# 2. Agréger les résultats
python3 ../../../tools/collect_benchmark_scores.py \
  --benchmark-case ../benchmark-case.json \
  --scores-dir     scores/ \
  --output         benchmark-report.json
```

Le script `benchmark_stability.py` présent dans ce dossier est conservé à titre historique (données simulées). Il est remplacé par `collect_benchmark_scores.py` qui opère sur des scores réels.
