#!/usr/bin/env python3
"""Connect staff animation selection to encounter-local Y toggle (Rev1)."""
import argparse, hashlib, json
from pathlib import Path
BASE_SHA256 = 'fe62d9e9d547c61b9e283d94cb0750c97904f664d3a8cb863a2b6904b3a8cf31'
OPTION_PC = 0x1c1ce
RESET_PC = 0x3f2400
FREE_INPUT_PC = 0x1a613
FREE_CODE_PC = 0x3f2440
STAFF_OPTION_PC = 0x3f2480
MENU_PCS = (0x1a3b5, 0x1a542)

def build(base):
    if hashlib.sha256(base).hexdigest() != BASE_SHA256:
        raise ValueError('Requires exact PanSpeed/PrepLR integrated base')
    assert base[OPTION_PC:OPTION_PC+4] == bytes.fromhex('af12447f')
    # Clear only the transient bit, not adjacent mode/WRAM bytes. Reproduce the
    # original menu sound call and its A/P result. Both entries are M=16.
    reset = bytes.fromhex('a980001c0610a92c002216aa806b')
    assert base[RESET_PC:RESET_PC+len(reset)] == b'\xff'*len(reset)
    assert base[FREE_INPUT_PC:FREE_INPUT_PC+6] == bytes.fromhex('ad2701898000')
    free_input = bytes.fromhex('ad2701898040d003821e0048290040d003820600a98000820300a90000e2208d0610c220685c21a6835c1ba683')
    assert base[FREE_CODE_PC:FREE_CODE_PC+len(free_input)] == b'\xff'*len(free_input)
    # Same toggle semantics as the existing attack helper, but use local short
    # branches. Avoid needless instruction delay at the staff audio boundary.
    staff_option=bytes.fromhex('add30729ff003ad00aad2501890040d00f8008ad0610898000d005af12447f6baf12447f890600d0040902006b29f9ff6b')
    assert base[STAFF_OPTION_PC:STAFF_OPTION_PC+len(staff_option)] == b'\xff'*len(staff_option)
    changes = [(STAFF_OPTION_PC,staff_option), (FREE_INPUT_PC,bytes.fromhex('5c40a4feeaea')), (FREE_CODE_PC,free_input), (OPTION_PC, bytes.fromhex('2280a4fe')),
               (RESET_PC, reset)]
    for pc in MENU_PCS:
        assert base[pc:pc+7] == bytes.fromhex('a92c002216aa80')
        changes.append((pc, bytes.fromhex('2200a4feeaeaea')))
    out = bytearray(base)
    for pc,data in changes: out[pc:pc+len(data)] = data
    out[0x7fdc:0x7fe0] = bytes.fromhex('ffff0000')
    check = sum(out) & 0xffff
    out[0x7fdc:0x7fe0] = (check^0xffff).to_bytes(2,'little')+check.to_bytes(2,'little')
    allowed={i for pc,data in changes for i in range(pc,pc+len(data))}|set(range(0x7fdc,0x7fe0))
    assert all(a==b or i in allowed for i,(a,b) in enumerate(zip(base,out)))
    return bytes(out), {'base_sha256':BASE_SHA256,'sha256':hashlib.sha256(out).hexdigest(),
       'regions':[{'pc':hex(pc),'bytes':len(data)} for pc,data in changes],
       'status':'targeted staff fixtures validated; audio waveform not identical','persistent_option_writes':False}

if __name__ == '__main__':
    p=argparse.ArgumentParser();p.add_argument('base',type=Path);p.add_argument('output',type=Path);p.add_argument('--report',type=Path);a=p.parse_args()
    out,report=build(a.base.read_bytes());a.output.write_bytes(out)
    if a.report:a.report.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps(report,indent=2))
