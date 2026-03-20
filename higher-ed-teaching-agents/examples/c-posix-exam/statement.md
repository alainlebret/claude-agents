# Examen machine — Superviseur de logs en C/POSIX

Vous devez implémenter un programme `supervisor` qui lance un processus fils, capture sa sortie standard au moyen d’un tube, préfixe chaque ligne par un horodatage, puis écrit le résultat dans un fichier de log.

## Fichiers requis
- `supervisor.c`
- `Makefile`

## Comportement attendu
- `./supervisor <logfile> <commande> [args...]`
- créer le processus fils avec `fork`
- rediriger la sortie standard du fils vers un tube
- lire le tube côté parent ligne par ligne
- préfixer chaque ligne par un horodatage en secondes
- écrire les lignes formatées dans `<logfile>`
- renvoyer le code de sortie du fils si celui-ci se termine normalement
- signaler les erreurs d’appels système sur `stderr`

## Simplifications interdites
- pas d’enveloppe shell
- pas de `system()`
- pas de boucle d’attente qui contourne la lecture du tube
