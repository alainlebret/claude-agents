# Tests exécutables

Exécuter :

```bash
bash run_tests.sh
```

Le script compile la référence et vérifie :
- la construction du binaire ;
- le comportement nominal de journalisation ;
- la propagation du code de retour ;
- l’échec contrôlé à l’ouverture du fichier de log ;
- l’échec contrôlé quand la commande est absente.

Remarque : les tests restent en anglais dans le code et les scripts, conformément à la politique de langue pour les livrables techniques.
