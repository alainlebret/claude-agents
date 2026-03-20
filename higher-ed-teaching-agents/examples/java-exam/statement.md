# Examen machine Java — Analyseur de logs

## Objectif
Écrire un programme Java qui compte les lignes contenant un niveau de log valide (`INFO`, `WARN`, `ERROR`).

## Entrée
Le programme reçoit un chemin de fichier en argument.

## Sortie
Afficher exactement `valid_lines=<N>` puis retourner `0`.
Si l'argument est absent ou le fichier inaccessible, afficher un message d'erreur sur `stderr` et retourner `2`.
