// SPDX-License-Identifier: GPL-3.0-only
// Execute the actual ROM growth-modifier routine in the bsnes WDC65816 core.
#include <processor/processor.hpp>
#include <processor/wdc65816/wdc65816.hpp>
#include <fstream>
#include <iostream>
#include <vector>
#include <iterator>
struct CPU : Processor::WDC65816 {
 std::vector<unsigned char> mem = std::vector<unsigned char>(1<<24);
 unsigned cycles=0,writes=0; bool outside=false;
 auto idle()->void override {cycles++;}
 auto read(uint a)->uint8 override {cycles++;return mem[a&0xffffff];}
 auto write(uint a,uint8 v)->void override {cycles++;writes++;mem[a&0xffffff]=v;if(a>0x1ff)outside=true;}
 auto lastCycle()->void override {}
 auto interruptPending() const->bool override{return false;}
 auto synchronizing() const->bool override{return false;}
};
int main(int argc,char**argv){if(argc!=2)return 2;std::ifstream f(argv[1],std::ios::binary);std::vector<unsigned char>b((std::istreambuf_iterator<char>(f)),{});CPU c;for(unsigned i=0;i<256;i++)c.mem[0xfe9100+i]=b[0x3f1100+i]; unsigned count=0;for(unsigned option=0;option<65536;option++)for(unsigned phase=0;phase<2;phase++)for(unsigned y=0;y<2;y++){c.power();c.r.e=0;c.r.p=1;c.r.pc.d=0xfe9100;c.r.b=0;c.r.x.w=0x1234;c.r.y.w=0x5678;c.r.s.w=0x1fc;c.mem[0x1fd]=0xff;c.mem[0x1fe]=0x7f;c.mem[0x1ff]=0;c.mem[0x7d3]=phase;c.mem[0x7d4]=0;c.mem[0x125]=0;c.mem[0x126]=y?0x40:0;c.mem[0x1006]=y?0x80:0;c.mem[0x1007]=0;c.mem[0x7f4412]=option;c.mem[0x7f4413]=option>>8;c.writes=0;unsigned steps=0;while(c.r.pc.d!=0x008000&&steps++<100)c.instruction();unsigned expected=y?((option&6)?option&~6:option|2):option;if(steps>=100||c.r.a.w!=expected||c.r.x.w!=0x1234||c.r.y.w!=0x5678||c.r.s.w!=0x1ff||c.writes||!c.r.p.c){std::cerr<<option<<" "<<phase<<" "<<y<<" failed\n";return 4;}count++;}std::cout<<count<<" cases passed: return value, X/Y/SP/carry, no writes\n";}
