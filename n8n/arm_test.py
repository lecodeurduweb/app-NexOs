"""Run the linked NexOS shell with simulated SVC calls."""
import sys
import json
from pathlib import Path
from elftools.elf.elffile import ELFFile
from unicorn import Uc, UC_ARCH_ARM64, UC_MODE_ARM, UC_HOOK_INTR
from unicorn.arm64_const import UC_ARM64_REG_SP, UC_ARM64_REG_X0, UC_ARM64_REG_X8
from compile import compile_flow

cpu = Uc(UC_ARCH_ARM64, UC_MODE_ARM)
base = 0x10000000000
cpu.mem_map(base, 0x100000)
cpu.reg_write(UC_ARM64_REG_SP, base+0x100000)
with open(sys.argv[1],'rb') as f:
    elf = ELFFile(f)
    for seg in elf.iter_segments():
        if seg['p_type']=='PT_LOAD':
            cpu.mem_write(seg['p_vaddr'],seg.data())
flow = json.loads(Path(__file__).with_name('example.json').read_text())
flow['nodes'][1]['parameters']['assignments']['assignments'][0]['value']='bad'
blob = compile_flow(flow)
commands = iter(b'n8n every 1 /disk/TEST.NXF\nn8n stop\nn8n\nn8n /disk/TEST.NXF\nn8n /disk/BAD.NXF\nexit\n')
out = bytearray()

def syscall(uc, interrupt, _):
    assert interrupt == 2
    nr = uc.reg_read(UC_ARM64_REG_X8)
    a,b,c,d = [uc.reg_read(UC_ARM64_REG_X0+i) for i in range(4)]
    if nr == 0:
        out.extend(uc.mem_read(b,c))
        result = c
    elif nr == 1:
        uc.mem_write(b,bytes([next(commands)]))
        result = 1
    elif nr == 2:
        uc.emu_stop()
        return
    elif nr == 31:
        result = 0
    elif nr == 4:
        result = 1
    elif nr == 5:
        result = 2000 if b'Timer armed' in out else 0
    elif nr == 6:
        uc.mem_write(a,b'ARM64\n')
        result = 6
    elif nr == 9:
        data = blob if uc.mem_read(a,b)==b'/disk/TEST.NXF' else blob[:-1]
        assert len(data) <= d
        uc.mem_write(c,data)
        result = len(data)
    else:
        raise AssertionError(nr)
    uc.reg_write(UC_ARM64_REG_X0,result)

cpu.hook_add(UC_HOOK_INTR,syscall)
cpu.emu_start(base,base+0x100000,count=1000000)
print(out.decode())
assert out.count(b'ARM64')==2 and b'data=ARM64' in out and b'Error: Invalid mode' in out
assert b'Invalid NXF' in out and b'Exiting' in out
assert out.count(b'Error: Invalid mode') == 2 and b'Timer stopped' in out
