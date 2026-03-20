# Contribuer à Higher Ed Teaching Agents

## Ce que vous pouvez contribuer

- **Nouveau skill** : un expert Claude pour une tâche pédagogique non couverte
- **Nouveau workflow** : une chaîne de skills pour un nouveau besoin
- **Nouvel exemple** : un cas concret dans une nouvelle discipline ou à un nouveau niveau
- **Correction** : amélioration d'un SKILL.md, d'un workflow, ou d'un outil Python
- **Traduction** : adapter la politique de langue à un autre contexte national

## Structure d'un skill

Chaque skill est un dossier dans `skills/` contenant un `SKILL.md` avec :

```markdown
---
name: nom-du-skill
description: Description courte — quand l'utiliser.
---

# Nom du Skill

## Goal
Ce que ce skill produit et pourquoi.

## Inputs
Ce qu'il faut fournir à Claude.

## Output contract
| Fichier | Description |
|---|---|
| `fichier.md` | Ce que contient ce fichier |

## Rules
- Règles non négociables.
```

## Structure d'un workflow

Chaque workflow est un dossier dans `workflows/` contenant :
- `WORKFLOW.md` : description humaine, chaîne de skills, points de contrôle
- `workflow-spec.json` (optionnel) : spec machine pour `run_workflow.py`

## Ajouter un exemple

Placez votre exemple dans `examples/<nom>/` avec au minimum :
- `mission.json` valide (`python3 tools/validate_mission.py --mission mission.json`)
- `README.md` expliquant les fichiers d'entrée et de sortie

## Soumettre une contribution

1. Fork le dépôt
2. Créez une branche : `git checkout -b feat/mon-skill`
3. Vérifiez que `python3 tools/validate_mission.py` passe sur vos exemples
4. Ouvrez une Pull Request avec une description claire du besoin couvert
