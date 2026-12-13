import json
import subprocess
import tempfile
from pathlib import Path
from compile import compile_flow, header

base = Path(__file__).parent
flow = json.loads((base/'example.json').read_text())
assert header(compile_flow(flow)) == (base.parent/'userspace/workflow.h').read_text()
source = """
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#define u_strcmp strcmp
#define u_strncmp strncmp
#define u_strlen strlen
#define u_puts(s) fputs(s,stdout)
#define nexos_syscall4(...) (-1)
#define SYS_NET_INFO 6
#define SYS_SVC_LIST 7
#define SYS_SYSINFO 5
#define nexos_syscall(call,buf,cap,z) snprintf((char *)(buf),cap,"%u",call)
#define nexos_syscall5(call,op,arg,n,buf,cap) snprintf((char *)(buf),cap,"9")
#undef nexos_syscall4
#define nexos_syscall4(call,path,n,buf,cap) snprintf((char *)(buf),cap,"8")
#include "n8n.h"
int main(void){
    unsigned char data[4096];
    size_t n = fread(data,1,sizeof data,stdin);
    if (!n) nx_command("");
    else if (nx_run(data,n)<0) return 2;
    return 0;
}
"""
with tempfile.TemporaryDirectory() as tmp:
    exe = tmp+'/test'
    subprocess.run(['cc','-I',base.parent/'userspace','-Wall','-Werror','-x','c','-','-o',exe],
                   input=source,text=True,check=True)
    def run(blob):
        return subprocess.check_output([exe],input=blob)
    good = b'Result\noperation=system\ndata=5\n'
    assert run(b'') == good
    blob = compile_flow(flow)
    assert run(blob) == good
    for i in range(len(blob)):
        bad = blob[:i] + bytes([blob[i]^1]) + blob[i+1:]
        assert subprocess.run([exe],input=bad).returncode == 2
    flow['nodes'][1]['parameters']['assignments']['assignments'][0]['value'] = 'bad'
    assert run(compile_flow(flow)) == b'Error: Invalid mode\n'
    flow['nodes'][2]['parameters']['conditions']['conditions'][0]['operator']['operation']='notEquals'
    node = flow['nodes'][3]
    for operation, cmd in zip(['system','network','services','storage','ai/status','tasks'],
                              ['5','6','7','8','9','5']):
        node['parameters']['operation']=operation
        assert run(compile_flow(flow)) == ('Result\noperation='+operation+'\ndata='+cmd+'\n').encode()
    node.update(type='n8n-nodes-base.set',typeVersion=3.4,parameters={
        'assignments':{'assignments':[dict(name='copy',type='string',value='={{ $json.mode }}')]}})
    assert run(compile_flow(flow)) == b'Result\ncopy=bad\n'
for target, error in [('Start','cycle'),('Missing','liaison')]:
    flow['connections']['Check']['main'][0][0]['node'] = target
    try:
        compile_flow(flow)
        raise AssertionError('invalid graph accepted')
    except ValueError as exc:
        assert error in str(exc)
print('NXF tests OK')
