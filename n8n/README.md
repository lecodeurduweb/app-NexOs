# NexOS et n8n — prototype 0.1

Base lecodeurduweb/NexOs, révision f822525. Depuis la racine du dépôt propre, appliquer le fichier avec `git apply /chemin/nexos-n8n.patch`. Le ZIP des sources contient déjà les modifications.

## Exécution locale sans Node.js

Le shell UART contient un workflow compilé à la fois. Le diagnostic fourni est déjà intégré. Pour le remplacer, exporter le workflow JSON depuis n8n et remplacer le chemin de l'exemple ci-dessous. Utiliser uniquement des workflows de confiance, sans secrets. Les valeurs sont visibles dans le binaire et sur UART.

```sh
python3 n8n/compile.py n8n/example.json userspace/workflow.h &&
./build.sh all
python3 scripts/mk_test_disk.py build/test_disk.img
./run.sh
```

Utiliser le disque de test uniquement sur une installation neuve. Voir docs/BUILD.md pour les dépendances. Au prompt nexos#, taper `n8n`. L’exemple définit mode=status, évalue IF et affiche les informations système puis Result et mode=status. Changer status en bad dans Config et recompiler pour obtenir Error: Invalid mode.

Le compilateur suit les connexions main, avec un item, 64 nœuds, 64 champs simples et 255 octets imprimables par valeur au maximum. Manual Trigger, Edit Fields (Set v3 manuel, chaînes littérales), IF v2 (une comparaison equals ou notEquals de {{ $json.champ }} à une chaîne, sensible à la casse), No Operation, Stop And Error (message) et NexOS System. Un champ absent interrompt IF. Le diagnostic local écrit sur UART et conserve les champs entrants. Le nœud distant renvoie operation et data. Les identifiants n8n ne sont pas acceptés par le compilateur. Utiliser l'exemple avant d'y associer un compte.

Aucun serveur n8n, moteur JavaScript, npm, éditeur, webhook, planificateur ou historique embarqué. Pas de boucles, de diffusion multiple ni de prise en charge générale des expressions. Certains paramètres avancés peuvent être ignorés. Vérifier la sortie avant utilisation.

## Nœud pour n8n auto-hébergé

Sur la machine exécutant n8n, placer le paquet dans un répertoire accessible. Avec le compte du service, dans son répertoire de données, créer le sous-dossier nodes si nécessaire puis y exécuter `npm install /chemin/n8n-nodes-nexos-0.1.0.tgz`. Redémarrer n8n avec les nœuds communautaires activés. Pour reconstruire le paquet, lancer `npm pack` dans n8n/ du dépôt.

Importer example.json. Dans NexOS, créer un identifiant NexOS API avec l’origine HTTPS du serveur et le jeton de session obtenu via POST /api/login (Basic, champ token de la réponse). Renouveler à expiration. Le certificat doit être reconnu par Node.js et correspondre au nom du serveur. Prévoir un relais HTTPS de confiance si nécessaire. Les opérations GET couvrent système, réseau, stockage, tâches, services et état IA selon les droits de la session.

## Vérification

Depuis la racine, avant de remplacer l’exemple, lancer `python3 -B n8n/test.py` et `node n8n/test.js`. Le premier compile le C sur l’hôte avec diagnostic simulé. Le second simule les appels HTTP. Le shell a également été compilé et lié en ELF AArch64 avec Zig 0.13. Démarrage QEMU, carte Pi, compilation complète GNU/Rust et chargement du paquet dans n8n restent à vérifier.
