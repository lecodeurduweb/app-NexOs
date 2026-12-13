# Catalogue NexOS Store

Le tableau de bord HTTPS de NexOS charge [catalog.json](catalog.json) depuis la branche main. Les six applications sont des workflows NXF1 de diagnostic. Leur sortie apparaît sur UART. Le numéro NX suivi de six chiffres est permanent, de NX000001 à NX999999.

Pour publier une nouvelle entrée, ajouter une opération à la fin de la liste de build.py, sans réordonner les identifiants existants. Pour un autre workflow, adapter la source JSON dans le générateur. Lancer depuis la racine du dépôt les commandes suivantes puis vérifier les changements du catalogue et des binaires avant de les publier ensemble.

```sh
python3 -B n8n/test.py
python3 -B store/build.py
git diff --stat
```

L’intégrité est contrôlée par SHA-256 et CRC32. Le dépôt public est la source de confiance. Restreindre les droits d’écriture sur main. Ne placer aucun secret dans les workflows.
