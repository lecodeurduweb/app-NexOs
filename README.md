# App NexOs

Applications pour [NexOs](https://github.com/lecodeurduweb/NexOs).

- [Compilateur de workflows](n8n/compile.py) pour le shell ARM64. Ce prototype prend en charge un sous-ensemble des nœuds n8n.
- [Nœud NexOS](n8n/NexOs.node.js) pour interroger le serveur depuis une instance n8n externe.

Consulter le [guide](n8n/README.md) et le [workflow de diagnostic](n8n/example.json).

Pour intégrer le prototype à une copie propre de NexOs basée sur f822525, depuis ce dépôt avec les deux projets côte à côte, lancer `git -C ../NexOs apply ../app-NexOs/nexos-n8n.patch`. Le correctif inclut les sources et le shell modifié.

Pour installer le nœud externe, utiliser le [paquet npm](n8n-nodes-nexos-0.1.0.tgz) selon le guide.

## Tests locaux

```sh
python3 -B n8n/test.py
node n8n/test.js
```
