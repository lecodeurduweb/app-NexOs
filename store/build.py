"""Generate the public catalog and deterministic NexOS applications."""
import hashlib
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parent
sys.path.insert(0, str(root.parent/'n8n'))
from compile import compile_flow

apps = [
    ('system','Système','Consulter la mémoire et le temps de fonctionnement.'),
    ('network','Réseau','Afficher les interfaces et la configuration IP.'),
    ('storage','Stockage','Lister les fichiers du disque FAT32.'),
    ('services','Services','Consulter les services et leur état.'),
    ('tasks','Tâches','Afficher les tâches et le résumé système.'),
    ('ai/status','NexOS AI','Vérifier l’état du moteur IA local.'),
]
catalog = []
for number,(operation,name,description) in enumerate(apps,1):
    flow = json.loads((root.parent/'n8n/example.json').read_text())
    flow['nodes'][3]['parameters']['operation'] = operation
    blob = compile_flow(flow)
    key = f'NX{number:06d}'
    (root/(key+'.NXF')).write_bytes(blob)
    catalog.append(dict(id=key,name=name,description=description,version='1.0.0',
                        size=len(blob),sha256=hashlib.sha256(blob).hexdigest()))
(root/'catalog.json').write_text(json.dumps(dict(format='NXF1',apps=catalog),
                                            indent=2,ensure_ascii=False)+'\n')
