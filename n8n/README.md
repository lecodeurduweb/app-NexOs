# Guide n8n pour NexOS

## Natif

Placer app-NexOs et NexOs côte à côte. Partir d’une copie propre du système à la révision f822525. Le correctif remplace la version initiale et inclut les sources du compilateur. Il ne faut pas superposer les deux versions. Installer les outils décrits dans NexOs/docs/BUILD.md.

```sh
cd NexOs
git apply --check ../app-NexOs/nexos-n8n.patch
git apply ../app-NexOs/nexos-n8n.patch
./build.sh all
python3 -B n8n/compile.py n8n/example.json FLOW.NXF
python3 scripts/mk_test_disk.py build/test_disk.img FLOW.NXF
./run.sh
```

La création du disque de test écrase cette image. Utiliser une image neuve ou sauvegarder les données avant de la régénérer. Pour plusieurs workflows, ajouter les fichiers NXF à la suite de FLOW.NXF. Les noms doivent avoir 1 à 8 caractères alphanumériques ASCII suivis de .NXF. Sur une partition FAT32 existante, copier les fichiers à sa racine hors ligne. Aucun nouveau build du système n’est requis pour changer ces fichiers.

Au prompt UART, utiliser au choix les commandes suivantes.

```text
n8n
n8n /disk/FLOW.NXF
n8n every 60 /disk/FLOW.NXF
n8n stop
```

La première commande lance l’exemple intégré. La seconde lit le fichier. Le minuteur du shell accepte 1 à 86400 secondes. Une seule programmation est active par session, avec une première exécution après le délai. Elle est suspendue pendant la saisie et perdue au redémarrage. Pour remplacer l’exemple intégré, compiler vers userspace/workflow.h et reconstruire le système.

Le diagnostic doit afficher operation=system et data suivi des informations système. Remplacer status par bad dans Config pour tester la branche Invalid mode.

### Compatibilité

- Manual Trigger, No Operation, Stop And Error avec message texte.
- Edit Fields v3 manuel avec chaînes et copie simple `={{ $json.champ }}`. Les expressions lisent les valeurs de l’étape précédente.
- IF v2 avec une comparaison de chaîne sensible à la casse, equals, notEquals, contains ou notContains. Un champ absent interrompt le workflow.
- NexOS renvoie operation et data. En local, data est le texte du diagnostic, limité à 1535 octets. System et Tasks utilisent SYS_SYSINFO, Storage liste /disk, Network et Services lisent leurs états et AI Status interroge le moteur IA. Sur le serveur externe, data contient la réponse JSON de l’API.

Un seul item, 64 nœuds, 64 champs simples, 255 octets par constante et 4095 octets par fichier NXF1. Le CRC32 détecte les altérations accidentelles. Il ne signe pas les fichiers. Utiliser des sources de confiance sans secrets. Les valeurs sont visibles sur UART. Les cycles, la diffusion multiple, les identifiants et les nœuds inconnus sont refusés. Les options avancées ne sont pas toutes interprétées. Pas de JavaScript arbitraire, de webhook ni de base d’exécutions dans le shell.

## Serveur

Sur un hôte Linux avec Docker Compose, depuis la racine de app-NexOs, exécuter les commandes suivantes.

```sh
docker compose up -d --build
curl -fsS http://127.0.0.1:5678/healthz/readiness
```

Ouvrir http://localhost:5678 sur cet hôte et créer le compte propriétaire. Le volume data conserve les workflows, la clé de chiffrement et la base SQLite. Sauvegarder le volume entier. Le port est limité à la boucle locale. Pour les webhooks externes, configurer un frontal HTTPS et WEBHOOK_URL avant publication. Aucun port public n’est ouvert par défaut.

Importer n8n/example.json dans l’éditeur. Dans le nœud NexOS, ajouter un identifiant NexOS API avec l’origine HTTPS de la carte accessible depuis le conteneur et le jeton de session issu de POST /api/login (Basic, champ token). Renouveler ce jeton à expiration. Le certificat doit correspondre au nom du serveur et être reconnu par Node.js. Pour une autorité privée, monter le certificat public en lecture seule et définir NODE_EXTRA_CA_CERTS vers ce fichier. Le conteneur ne peut pas atteindre la carte via son propre localhost.

Exécuter le workflow. Vérifier la sortie du nœud NexOS. Choisir System, Network, Storage, Services, Tasks ou AI Status selon les droits de session. Conserver une copie sans identifiants pour la compilation native.

Pour une instance auto-hébergée existante, installer n8n-nodes-nexos-0.1.0.tgz avec npm install depuis le dossier nodes de son répertoire de données puis redémarrer n8n. Pour reconstruire le paquet, exécuter npm pack dans n8n/.
