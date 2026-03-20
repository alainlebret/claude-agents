# Examen machine C++ — Parseur de logs simplifié

## Objectif
Écrire un programme C++ qui lit un fichier de logs texte et affiche le nombre de lignes valides.

## Entrée
Le programme reçoit un chemin de fichier en argument.

## Règle minimale de validité
Une ligne est valide si elle contient au moins un caractère `:`.

## Sortie
Afficher exactement: `valid_lines=<N>` puis retourner `0`.
En cas d'erreur d'usage (argument manquant), afficher un message sur `stderr` et retourner `2`.
