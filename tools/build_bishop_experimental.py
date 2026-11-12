#!/usr/bin/env python3
"""Development: bishop Elice plus sisters, Elice, mercenaries and heroes. Runtime validation required."""
import argparse,json,struct,hashlib
from pathlib import Path
import build_hair_patch as mounted
import build_dismounted_patch as dis
import build_hero_experimental as previous
from inspect_bishop_elice import derive
BASE=0x370000
PAL=0x371000

def build(rom,mc,dc,mapping,colours):
 out,prior=previous.build(rom,mc,dc,mapping,colours);out=bytearray(out)
 m=derive(rom);p=int(m['palette_pointer_bus'],16);from inspect_pegasus_frames import pc
 pal=bytearray(rom[pc(p):pc(p)+256])
 for v in m['proposed_colours']:struct.pack_into('<H',pal,v['word_index']*2,int(v['proposed'],16))
 verification={k:m[k] for k in ('frames','nonhair_rgb_checks','nonhair_rgb_differences')}
 assert all(pal[i]==rom[pc(p)+i] for i in range(256) if i not in (20,21,148,149))
 out[PAL:PAL+256]=pal;off=mounted.TABLE_PC+77*3;out[off:off+3]=mounted.bus(PAL).to_bytes(3,'little')
 a=dis.Asm();a.emit(0x48);a.word(0x29,255);a.word(0xc9,0x18);a.cond(0xd0,'previous');a.emit(0x8a);a.word(0x29,255);a.word(0xc9,0x32);a.cond(0xd0,'previous');a.emit(0x68);a.word(0xa9,77);a.jump(0x86e6e8)
 a.label('previous');a.emit(0x68);a.jump(mounted.bus(previous.CODE));code=a.done();out[BASE:BASE+len(code)]=code
 out[0x366c3:0x366c8]=mounted.longjump(mounted.bus(BASE))+b'\xea';mounted.checksum(out)
 return bytes(out),dict(status='DEVELOPMENT_BISHOP_HERO_MERCENARY_SISTERS_NOT_DISTRIBUTED',input_sha256=hashlib.sha256(rom).hexdigest(),output_sha256=hashlib.sha256(out).hexdigest(),sisters_base_sha256=prior['output_sha256'],elice=m['proposed_colours'],static_verification=verification,selector_hex=code.hex(),selector_pc=BASE,palette_pc=PAL,unchanged_layout=True,mercenaries_enabled=True)

def main():
 p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('--config',default='config/dismounted-sisters-experimental.json');p.add_argument('--mapping',default='docs/dismounted-remap-manifest.json');p.add_argument('--out',required=True);p.add_argument('--report',required=True);p.add_argument('--ips',required=True);a=p.parse_args()
 for d in (a.out,a.report,a.ips):assert Path(d).resolve()!=Path(a.rom).resolve()
 cp=Path(a.config);c=json.loads(cp.read_text());b=Path(a.rom).read_bytes();o,r=build(b,json.loads((cp.parent/c['mounted_config']).read_text()),c['dismounted'],json.loads(Path(a.mapping).read_text()),json.loads(Path('config/mercenary-hair-proposed.json').read_text())['characters'])
 Path(a.out).write_bytes(o);Path(a.report).write_text(json.dumps(r,indent=2)+'\n');Path(a.ips).write_bytes(mounted.ips_patch(b,o))
if __name__=='__main__':main()
