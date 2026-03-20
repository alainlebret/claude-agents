# claude-agents

Une collection d'écosystèmes de compétences et de pipelines pour Claude Code — des pipelines pilotés par IA pour des domaines       
professionnels spécialisés.

Chaque sous-projet est un ensemble autonome : compétences, pipelines, outils de validation et exemples. Ils s'installent            
indépendamment les uns des autres.

---             

## Projets

| Projet | Description | État |
|---|---|---|
| [higher-ed-teaching-agents](higher-ed-teaching-agents/) | Examens, TP, cours, correction de copies — pour enseignants en          
informatique | beta |

D'autres projets à venir.

---

## Fonctionnement

Chaque projet fournit :                                                                                                             

- **Des compétences** — spécifications de prompts experts (`SKILL.md`)
- **Des pipelines** — pipelines de compétences pour des tâches de bout en bout
- **Un orchestrateur** — une commande slash Claude Code qui pilote l'ensemble
- **Des outils de validation** — scripts Python vérifiant la qualité et la cohérence des artefacts                                  

Installez un projet une seule fois, puis utilisez sa commande depuis n'importe quel dossier :

```bash
cd ~/.claude/higher-ed-teaching-agents
bash install.sh # --> installe /enseignement et /teaching dans Claude Code
```

---

## Prérequis

- https://claude.ai/code (claude --version)
- Python 3 (bibliothèque standard uniquement)

---                                                                                                                                 

## État actuel

Ce dépôt est en construction active et actuellement en bêta publique.
Les PR externes ne sont pas encore acceptées.
L'ouverture au signalement d'issues pourra être activée plus tard, une fois la structure stabilisée.

---

## Licence

MIT — voir LICENSE.
