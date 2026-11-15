// SPDX-License-Identifier: GPL-3.0-only
// Actual new ROM hooks executed in bsnes WDC65816. M=X=16, E=0, DB=D=0.
// Sound routine is stubbed to RTL: this verifies call inputs, NOT sound output.
#include <processor/processor.hpp>
#include <processor/wdc65816/wdc65816.hpp>
#include <fstream>
#include <iostream>
#include <vector>
#include <iterator>
struct CPU:Processor::WDC65816{
 std::vector<unsigned char> mem=std::vector<unsigned char>(1<<24);unsigned badwrites=0,sound=0;
 auto idle()->void override{} auto read(uint a)->uint8 override{return mem[a&0xffffff];}
 auto write(uint a,uint8 v)->void override{a&=0xffffff;mem[a]=v;if(!((a>=0x100&&a<=0x1ff)||a==0x1006||a==0x1007||a==0x15||a==0x16||a==0xc31||a==0xc32))badwrites++;}
 auto lastCycle()->void override{} auto interruptPending()const->bool override{return false;} auto synchronizing()const->bool override{return false;}
 void init(unsigned pc,unsigned p,unsigned marker){power();r.e=0;r.p=p;r.pc.d=pc;r.b=0;r.d.w=0;r.x.w=0x1234;r.y.w=0x5678;r.s.w=0x1ff;r.a.w=0xabcd;mem[0x1006]=marker;mem[0x1007]=marker>>8;badwrites=0;sound=0;}
 bool run(unsigned stop){for(unsigned i=0;i<100;i++){if(r.pc.d==stop)return true;if(r.pc.d==0x80aa16){if(r.a.w!=0x2c)return false;sound++;}instruction();}return false;}
};
int main(int argc,char**argv){if(argc!=2)return 2;std::ifstream f(argv[1],std::ios::binary);std::vector<unsigned char>b((std::istreambuf_iterator<char>(f)),{});CPU c;for(unsigned bank=0x80;bank<=0xff;bank++)for(unsigned a=0x8000;a<=0xffff;a++)c.mem[(bank<<16)|a]=b[((bank&0x7f)<<15)|(a&0x7fff)];unsigned count=0;
 auto test=[&](unsigned yi,unsigned cmd,unsigned menu,unsigned p,unsigned marker){c.init(0x81c0d2,p,marker);c.r.a.w=0xc0d2;c.r.y.w=yi;c.mem[0x8d5]=cmd;c.mem[0x8d6]=0x55;c.mem[0xc14]=menu;c.mem[0xc15]=0xaa;c.mem[0xc31]=0xd2;c.mem[0xc32]=0xc0;c.mem[0x15]=0x14;c.mem[0x16]=0xc0;bool isy=yi==14,accept=isy&&cmd==13&&menu==1;unsigned stop=isy?(accept?0x81c024:0x81c013):0x81c0d7;unsigned ea=isy?(accept?0xc024:0xc013):(0xc000|menu);unsigned ep=isy?((p&0x7d)|0x80):((p&0x7d)|0x20|((menu&128)?128:0)|(menu==0?2:0));unsigned em=accept?(marker|128):marker;unsigned callback=isy?(accept?0xc024:0xc013):0xc0d2;bool ok=c.run(stop)&&c.r.a.w==ea&&c.r.p==ep&&c.r.x.w==0x1234&&c.r.y.w==(accept?8:yi)&&c.r.s.w==0x1ff&&!c.badwrites&&c.mem[0x1006]==(em&255)&&c.mem[0x1007]==(em>>8)&&c.mem[0x15]==0x14&&c.mem[0x16]==0xc0&&c.mem[0xc31]==(callback&255)&&c.mem[0xc32]==(callback>>8);if(!ok){std::cerr<<"FAIL Y="<<std::hex<<yi<<" cmd="<<cmd<<" menu="<<menu<<" P="<<p<<" actualP="<<(unsigned)c.r.p<<" A="<<c.r.a.w<<"\n";exit(4);}count++;};
 for(unsigned cmd=0;cmd<256;cmd++)for(unsigned menu=0;menu<256;menu++)for(unsigned p:{0u,1u,0x40u,0x41u})test(14,cmd,menu,p,0x55a5);
 for(unsigned yi=0;yi<65536;yi++)for(unsigned p:{0u,1u,0x40u,0x41u})test(yi,13,1,p,0xaa02);
 for(unsigned menu=0;menu<256;menu++)for(unsigned p=0;p<256;p++){if(p&0x30)continue;test(12,13,menu,p,0x3f80);}
 for(unsigned marker=0;marker<65536;marker++)test(14,13,1,0xcf,marker);
 std::cout<<count<<" cases passed: v2 Y accepted/no-op and original X continuation; A/X/Y/P/SP; callback/scratch; marker; write scope. M=X=16 E=0 DB=D=0.\n";}
