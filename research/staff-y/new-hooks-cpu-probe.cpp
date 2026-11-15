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
 auto write(uint a,uint8 v)->void override{a&=0xffffff;mem[a]=v;if(!((a>=0x100&&a<=0x1ff)||a==0x1006||a==0x1007))badwrites++;}
 auto lastCycle()->void override{} auto interruptPending()const->bool override{return false;} auto synchronizing()const->bool override{return false;}
 void init(unsigned pc,unsigned p,unsigned marker){power();r.e=0;r.p=p;r.pc.d=pc;r.b=0;r.d.w=0;r.x.w=0x1234;r.y.w=0x5678;r.s.w=0x1ff;r.a.w=0xabcd;mem[0x1006]=marker;mem[0x1007]=marker>>8;badwrites=0;sound=0;}
 bool run(unsigned stop){for(unsigned i=0;i<100;i++){if(r.pc.d==stop)return true;if(r.pc.d==0x80aa16){if(r.a.w!=0x2c)return false;sound++;}instruction();}return false;}
};
int main(int argc,char**argv){if(argc!=2)return 2;std::ifstream f(argv[1],std::ios::binary);std::vector<unsigned char>b((std::istreambuf_iterator<char>(f)),{});if(b.size()!=0x400000)return 3;CPU c;for(unsigned bank=0x80;bank<=0xff;bank++)for(unsigned a=0x8000;a<=0xffff;a++)c.mem[(bank<<16)|a]=b[((bank&0x7f)<<15)|(a&0x7fff)];c.mem[0x80aa16]=0x6b;unsigned resetcount=0,inputcount=0;
 for(unsigned entry:{0x83a3b5,0x83a542})for(unsigned marker=0;marker<65536;marker++)for(unsigned p:{0u,1u,0x40u,0x41u}){c.init(entry,p,marker);if(!c.run(entry+7)||c.sound!=1||c.r.a.w!=0x2c||c.r.p!=p||c.r.x.w!=0x1234||c.r.y.w!=0x5678||c.r.s.w!=0x1ff||c.badwrites||c.mem[0x1006]!=(marker&0x7f)||c.mem[0x1007]!=(marker>>8)){std::cerr<<"reset failed "<<std::hex<<entry<<" "<<marker<<" "<<p<<"\n";return 4;}resetcount++;}
 for(unsigned buttons=0;buttons<65536;buttons++)for(unsigned marker:{0u,0xffffu,0x5580u,0xaa02u})for(unsigned p:{0u,1u,0x40u,0x41u}){c.init(0x83a613,p,marker);c.mem[0x127]=buttons;c.mem[0x128]=buttons>>8;bool accept=buttons&0x4080;unsigned stop=accept?0x83a621:0x83a61b;unsigned expectedlow=accept?((buttons&0x4000)?0x80:0):(marker&255);unsigned flags=p|((buttons&0x8000)?0x80:0)|((accept?(buttons==0):true)?2:0);if(!c.run(stop)||c.r.a.w!=buttons||c.r.p!=flags||c.r.x.w!=0x1234||c.r.y.w!=0x5678||c.r.s.w!=0x1ff||c.badwrites||c.mem[0x1006]!=expectedlow||c.mem[0x1007]!=(marker>>8)){std::cerr<<"input failed "<<std::hex<<buttons<<" "<<marker<<" "<<p<<" actualP="<<(unsigned)c.r.p<<" expectedP="<<flags<<" pc="<<c.r.pc.d<<"\n";return 5;}inputcount++;}
 std::cout<<resetcount<<" reset cases; "<<inputcount<<" input cases passed. M=X=16 E=0 DB=D=0; audio stubbed.\n";
}
