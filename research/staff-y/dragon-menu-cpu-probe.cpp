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
int main(int argc,char**argv){if(argc!=2)return 2;std::ifstream f(argv[1],std::ios::binary);std::vector<unsigned char>b((std::istreambuf_iterator<char>(f)),{});if(b.size()!=0x400000)return 3;CPU c;for(unsigned bank=0x80;bank<=0xff;bank++)for(unsigned a=0x8000;a<=0xffff;a++)c.mem[(bank<<16)|a]=b[((bank&0x7f)<<15)|(a&0x7fff)];unsigned count=0;
 auto test=[&](unsigned buttons,unsigned direction,unsigned cmd,unsigned menu,unsigned p,unsigned marker){c.init(0x81c00d,p,marker);c.mem[0x8d5]=cmd;c.mem[0x8d6]=0x55;c.mem[0xc14]=menu;c.mem[0xc15]=0xaa;c.mem[0x127]=buttons;c.mem[0x128]=buttons>>8;c.mem[0x129]=direction;c.mem[0x12a]=direction>>8;c.mem[0x15]=0x34;c.mem[0x16]=0x12;c.mem[0xc31]=0x78;c.mem[0xc32]=0x56;bool accept=cmd==13&&menu==1&&!(direction&0xf00)&&!(buttons&0x8040)&&(buttons&0x4000);unsigned stop=accept?0x81c024:0x81d7f2;unsigned expectedmarker=accept?(marker|0x80):marker;bool ok=c.run(stop)&&c.r.a.w==(accept?0xc024:0xc014)&&c.r.p==((p&0x7d)|0x80)&&c.r.x.w==0x1234&&c.r.y.w==(accept?8:0x5678)&&c.r.s.w==0x1ff&&!c.badwrites&&c.mem[0x1006]==(expectedmarker&255)&&c.mem[0x1007]==(expectedmarker>>8)&&c.mem[0x15]==(accept?0x14:0x34)&&c.mem[0x16]==(accept?0xc0:0x12)&&c.mem[0xc31]==(accept?0x24:0x78)&&c.mem[0xc32]==(accept?0xc0:0x56);if(!ok){std::cerr<<"FAIL buttons="<<std::hex<<buttons<<" direction="<<direction<<" cmd="<<cmd<<" menu="<<menu<<" P="<<p<<" actualP="<<(unsigned)c.r.p<<"\n";exit(4);}count++;};
 for(unsigned buttons=0;buttons<65536;buttons++)for(unsigned mode=0;mode<4;mode++)for(unsigned p:{0u,1u,0x40u,0x41u})test(buttons,mode==3?0x100:0,mode==1?0:13,mode==2?0:1,p,0x55a5);
 for(unsigned direction=0;direction<65536;direction++)for(unsigned p:{0u,1u,0x40u,0x41u})test(0x4000,direction,13,1,p,0xaa02);
 for(unsigned marker=0;marker<65536;marker++)test(0x4000,0,13,1,0xcf,marker);
 std::cout<<count<<" cases passed: native fallback flags; Y A/X/Y/P/SP; dispatcher scratch; marker preservation; write scope. M=X=16 E=0 DB=D=0.\n";}
