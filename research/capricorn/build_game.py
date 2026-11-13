#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-only
import subprocess,concurrent.futures,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
up=Path(sys.argv[1]).resolve();out=ROOT/'build';out.mkdir(exist_ok=True)
cpp=['emulator/emulator.cpp']+[f'sfc/{p}.cpp' for p in ['interface/interface','system/system','controller/controller','cartridge/cartridge','memory/memory','cpu/cpu','smp/smp','dsp/dsp','ppu/ppu','ppu-fast/ppu','expansion/expansion','coprocessor/coprocessor','slot/slot']]+[f'processor/{p}/{p}.cpp' for p in ['wdc65816','spc700','arm7tdmi']]
c=['libco/libco.c']+[f'bsnes/gb/Core/{p}.c' for p in ['apu','camera','rumble','display','gb','joypad','mbc','memory','printer','random','rewind','save_state','sgb','sm83_cpu','timing']]
units=[up/p for p in c]+[up/'bsnes'/p for p in cpp]
def compile(item):
 i,src=item;cmd=['gcc' if src.suffix=='.c' else 'g++','-c',str(src),'-o',str(out/f'{i}.o'),'-std=c11' if src.suffix=='.c' else '-std=c++17','-O2','-fno-strict-aliasing','-fwrapv','-w','-DGB_INTERNAL','-DGB_DISABLE_DEBUGGER','-DGB_DISABLE_CHEATS','-D_GNU_SOURCE','-DGB_VERSION="1.0.2"','-DNDEBUG','-I'+str(up),'-I'+str(up/'bsnes')];subprocess.run(cmd,check=True)
with concurrent.futures.ThreadPoolExecutor(4) as e:list(e.map(compile,enumerate(units)))
compile((len(units),ROOT/'game_probe.cpp'))
subprocess.run(['g++','-o',str(ROOT/'game-probe')]+[str(out/f'{i}.o') for i in range(len(units)+1)]+['-ldl','-lm','-pthread'],check=True)
