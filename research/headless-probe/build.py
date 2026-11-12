#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
"""Build against an independently supplied bsnes source directory."""
import subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
UP=Path(sys.argv[1]).resolve(); OUT=ROOT/'build';OUT.mkdir(exist_ok=True)
cpp=['emulator/emulator.cpp']+[f'sfc/{p}.cpp' for p in ['interface/interface','system/system','controller/controller','cartridge/cartridge','memory/memory','cpu/cpu','smp/smp','dsp/dsp','ppu/ppu','ppu-fast/ppu','expansion/expansion','coprocessor/coprocessor','slot/slot']]+[f'processor/{p}/{p}.cpp' for p in ['wdc65816','spc700','arm7tdmi']]
c=['libco/libco.c']+[f'bsnes/gb/Core/{p}.c' for p in ['apu','camera','rumble','display','gb','joypad','mbc','memory','printer','random','rewind','save_state','sgb','sm83_cpu','timing']]
units=[UP/p for p in c]+[UP/'bsnes'/p for p in cpp]+[ROOT/'probe.cpp']
for i,src in enumerate(units):
 obj=OUT/(str(i)+'.o')
 subprocess.run(['gcc' if src.suffix=='.c' else 'g++','-c',str(src),'-o',str(obj),'-std=c11' if src.suffix=='.c' else '-std=c++17','-O0','-fno-strict-aliasing','-fwrapv','-Wno-multichar','-Wno-narrowing','-DGB_INTERNAL','-DGB_DISABLE_DEBUGGER','-DGB_DISABLE_CHEATS','-D_GNU_SOURCE','-DGB_VERSION="1.0.2"','-DNDEBUG','-I'+str(UP),'-I'+str(UP/'bsnes')],check=True)
subprocess.run(['g++','-o',str(OUT/'probe')]+[str(OUT/(str(i)+'.o')) for i in range(len(units))]+['-ldl','-lm','-pthread'],check=True)
