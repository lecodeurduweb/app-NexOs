import json
import subprocess
import tempfile
from pathlib import Path
from compile import compile_flow

base = Path(__file__).parent
flow = json.loads((base/'example.json').read_text())
assert compile_flow(flow) == (base.parent/'userspace/workflow.h').read_text()
with tempfile.TemporaryDirectory() as tmp:
    for mode, expected in [('status','SYS\nResult\nmode=status\n'),('bad','Error: Invalid mode\n')]:
        flow['nodes'][1]['parameters']['assignments']['assignments'][0]['value'] = mode
        source = """
#include <stdio.h>
#include <string.h>
#define u_strcmp strcmp
#define u_puts(s) fputs(s,stdout)
#define print_sysinfo() puts("SYS")
""" + compile_flow(flow) + 'int main(void){run_n8n();run_n8n();}'
        exe = tmp+'/test'
        subprocess.run(['cc','-Wall','-Werror','-x','c','-','-o',exe],input=source,text=True,check=True)
        assert subprocess.check_output([exe],text=True) == expected*2
for target, error in [('Start','cycle'),('Missing','liaison')]:
    flow['connections']['Check']['main'][0][0]['node'] = target
    try:
        compile_flow(flow)
        raise AssertionError('invalid graph accepted')
    except ValueError as exc:
        assert error in str(exc)
print('EL0 workflow tests OK')
