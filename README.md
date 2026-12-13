# App NexOs

## [Catalogue NexOS Store](store/)

Sur NexOS avec le Store intégré, ouvrir **Store** dans le tableau de bord HTTPS administrateur. Les applications installées sur disque restent utilisables hors ligne. Le correctif historique de ce dépôt est réservé à la version f822525 sans Store.

Deux modes d’exécution pour [NexOs](https://github.com/lecodeurduweb/NexOs), base f822525.

| Besoin | Installation |
|---|---|
| Exécuter un workflow hors ligne depuis le shell ARM64 | [Interpréteur natif](n8n/README.md#natif) |
| Éditer des workflows, utiliser les webhooks, les intégrations et l’historique de n8n | [Serveur officiel sur une machine Docker](n8n/README.md#serveur) |

Le serveur Node.js reste sur la machine hôte. L’interpréteur EL0 exécute un sous-ensemble des workflows sans réseau. Les deux modes utilisent le même [exemple](n8n/example.json).

## Vérifications

Depuis la racine avec Python 3, un compilateur C et Node.js, lancer les commandes suivantes.

```sh
python3 -B n8n/test.py
node n8n/test.js
docker compose config -q
```

Le test ARM64 utilise Unicorn et pyelftools. Après compilation du shell, lancer `python3 -B n8n/arm_test.py ../NexOs/build/userspace/init.elf`. Les appels système sont simulés.

Le binaire ARM64 a été testé en émulation utilisateur avec Zig 0.13. Le serveur et le CLI n8n 2.50.9 extraits de l’image officielle ont démarré sur Linux x86-64. Le CLI a exécuté le workflow avec une API HTTPS locale de test. Le démarrage de la pile Compose, le noyau complet sous QEMU et le matériel Pi restent à valider.
