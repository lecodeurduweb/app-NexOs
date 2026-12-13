"""Translate a bounded, single-item n8n workflow to NexOS bytecode."""
import json
import re
import sys
import struct
import zlib
from pathlib import Path


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def literal(value):
    check(isinstance(value, str) and len(value.encode()) <= 255 and
          not value.startswith('=') and all(c.isprintable() for c in value),
          "chaîne littérale imprimable de 255 octets maximum attendue")
    return value.encode() + b'\0'


def compile_flow(flow):
    nodes = {n['name']: n for n in flow['nodes']}
    check(0 < len(nodes) == len(flow['nodes']) <= 64, "1 à 64 noms uniques")
    edges = flow['connections']
    check(edges.keys() <= nodes.keys(), "source inconnue")
    index = {name: i for i, name in enumerate(nodes)}
    fields = {}
    starts = []
    code = []
    graph = {}

    def field(key):
        check(re.fullmatch('[a-zA-Z_][a-zA-Z_0-9]{0,47}', key), "champ simple requis")
        return fields.setdefault(key, len(fields))

    for name, n in nodes.items():
        check(not any(n.get(k) for k in ('disabled','credentials','executeOnce','retryOnFail','continueOnFail'))
              and n.get('onError','stopWorkflow') == 'stopWorkflow', name + ': options incompatibles')
        kind = n['type']
        p = n['parameters']
        out = edges.get(name, {})
        branches = out.get('main', [])
        check(out.keys() <= {'main'} and len(branches) <= (2 if kind == 'n8n-nodes-base.if' else 1),
              name + ': sorties invalides')
        targets = []
        graph[name] = []
        for port in branches:
            check(len(port) <= 1, "diffusion multiple non prise en charge")
            target = 255
            if port:
                link = port[0]
                dst = link['node']
                check(link['type'] == 'main' and link['index'] == 0 and dst in nodes, "liaison invalide")
                graph[name].append(dst)
                target = index[dst]
            targets.append(target)
        targets += [255, 255]
        op_id, payload = 0, b''
        if kind == 'n8n-nodes-base.manualTrigger':
            starts.append(name)
        elif kind == 'n8n-nodes-base.set':
            check(3 <= n['typeVersion'] < 4 and p.keys() <= {'assignments','includeOtherFields','options','mode'}
                  and not p.get('options') and p.get('mode','manual') == 'manual', name + ': Set v3 manuel requis')
            assignments = {}
            for a in p['assignments']['assignments']:
                key = field(a['name'])
                check(a['type'] == 'string' and key not in assignments, 'affectation string unique requise')
                value = a['value']
                ref = re.fullmatch(r'=\{\{\s*\$json\.(\w+)\s*\}\}', value)
                assignments[key] = bytes([field(ref[1])]) if ref else b'\xff' + literal(value)
            check(type(p.get('includeOtherFields', False)) is bool, 'includeOtherFields bool requis')
            op_id = 2 if p.get('includeOtherFields') else 1
            payload = b''.join(bytes([key]) + val for key,val in assignments.items())
        elif kind == 'n8n-nodes-base.if':
            c = p['conditions']
            check(2 <= n['typeVersion'] < 3 and len(c['conditions']) == 1 and
                  c.get('options',{}).get('caseSensitive', True) is True and not p.get('options')
                  and not p.get('looseTypeValidation'), 'IF v2 sensible à la casse requis')
            rule = c['conditions'][0]
            m = re.fullmatch(r'=\{\{\s*\$json\.(\w+)\s*\}\}', rule['leftValue'])
            op = rule['operator']
            check(m and op['type']=='string' and op['operation'] in ('equals','notEquals','contains','notContains'), 'IF string non reconnu')
            key = field(m[1])
            op_id = 11 if op['operation'] in ('contains','notContains') else 3
            if op['operation'] in ('notEquals','notContains'):
                targets[:2] = targets[1::-1]
            payload = bytes([key]) + literal(rule['rightValue'])
        elif kind == 'n8n-nodes-base.stopAndError':
            check(p.get('errorType','errorMessage')=='errorMessage', 'message texte requis')
            op_id, payload = 4, literal(p['errorMessage'])
        elif kind == 'n8n-nodes-nexos.nexOs':
            operations = ['system','network','services','storage','ai/status','tasks']
            operation = p.get('operation','system')
            op_id = 5 + operations.index(operation)
            payload = bytes([field('operation'),field('data')]) + literal(operation)
        else:
            check(kind == 'n8n-nodes-base.noOp', 'type non pris en charge: ' + kind)
        check(len(fields)<=64 and len(payload)<4096, 'workflow trop grand')
        code.append(struct.pack('<BBBH',op_id,*targets[:2],len(payload)) + payload)

    check(len(starts)==1 and len(fields)<=64, "un Manual Trigger et 64 champs maximum")
    seen = set()
    def visit(name, path):
        check(name not in path, 'cycle détecté')
        if name not in seen:
            seen.add(name)
            for dst in graph[name]:
                visit(dst, path | {name})
    visit(starts[0], set())
    check(len(seen)==len(nodes), 'nœud inaccessible')
    names = b''.join(literal(k) for k in fields)
    body = bytes([len(nodes),index[starts[0]],len(fields)]) + names + b''.join(code)
    check(len(body)+8 < 4096, 'limite de 4095 octets dépassée')
    return b'NXF1' + struct.pack('<I',zlib.crc32(body)) + body


def header(blob):
    return 'static const unsigned char builtin_flow[] = {\n' + ''.join(
        '    ' + ', '.join(map(str,blob[i:i+16])) + ',\n'
        for i in range(0,len(blob),16)) + '};\n'


if __name__ == '__main__':
    try:
        src, dst = sys.argv[1:]
        blob = compile_flow(json.loads(Path(src).read_text()))
        if dst.endswith('.h'):
            Path(dst).write_text(header(blob))
        else:
            Path(dst).write_bytes(blob)
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        sys.exit(f'n8n: {exc}')
