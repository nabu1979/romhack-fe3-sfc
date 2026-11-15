"""Exhaustive two-byte weapon-domain tests of emitted helper machine code."""
import add_staff_recipient_hair as m

def execute(code,ret,wr,wl):
    pc=0;a=0;c=False;z=False;steps=0
    while steps<100:
        steps+=1;op=code[pc];pc+=1
        if op==0xa3:pc+=1;a=ret;z=a==0
        elif op in (0xad,0x29,0xc9):
            v=int.from_bytes(code[pc:pc+2],'little');pc+=2
            if op==0xad:a={0x75f:wr|(wl<<8),0x760:wl|0xab00}[v];z=a==0
            if op==0x29:a&=v;z=a==0
            if op==0xc9:c=a>=v;z=a==v
        elif op in (0xf0,0x90,0xb0,0x80):
            d=int.from_bytes(code[pc:pc+1],'little',signed=True);pc+=1
            if {0xf0:z,0x90:not c,0xb0:c,0x80:True}[op]:pc+=d
        elif op==0x38:c=True
        elif op==0x18:c=False
        elif op==0x6b:return c
        else:raise AssertionError(hex(op))
    raise AssertionError('no RTL')

if __name__=='__main__':
    count=0
    for kind,rs,ls in [('palette',[0xe501],[0xe5d4]),('gfx',[0xe815,0xe85c],[0xe8eb,0xe932]),('anim',[0xf31e],[0xf345])]:
        code=m.helper(kind)
        for wr in range(256):
            for wl in range(256):
                physical=wr<0x29 and wl<0x29 and wr!=9 and wl!=9
                for ret,side in [(r,'right')for r in rs]+[(r,'left')for r in ls]+[(0x1234,'unknown')]:
                    own,other=(wr,wl) if side=='right' else (wl,wr)
                    expected=physical or(side!='unknown' and 0x40<=other<0x4f and not 0x40<=own<0x4f)
                    assert execute(code,ret,wr,wl)==expected,(kind,ret,wr,wl)
                    count+=1
    print(f'{count} machine-code policy cases passed')
