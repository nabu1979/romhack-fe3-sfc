// SPDX-License-Identifier: GPL-3.0-only
#include <processor/processor.hpp>
#include <processor/wdc65816/wdc65816.hpp>
#include <fstream>
#include <iostream>
#include <vector>
#include <iterator>
struct CPU:Processor::WDC65816 {std::vector<unsigned char>mem=std::vector<unsigned char>(1<<24);unsigned writes=0;auto idle()->void override{}auto read(uint a)->uint8 override{return mem[a&0xffffff];}auto write(uint a,uint8 v)->void override{writes++;mem[a&0xffffff]=v;}auto lastCycle()->void override{}auto interruptPending()const->bool override{return false;}auto synchronizing()const->bool override{return false;}};
int main(int argc,char**argv){std::ifstream f(argv[1],std::ios::binary);std::vector<unsigned char>b((std::istreambuf_iterator<char>(f)),{});CPU c;for(unsigned i=0;i<64;i++)c.mem[0xfea4c0+i]=b[0x3f24c0+i];unsigned count=0;for(unsigned option=0;option<256;option++)for(unsigned marker=0;marker<256;marker++)for(unsigned carry=0;carry<2;carry++){c.power();c.r.e=0;c.r.p=0x20|carry;c.r.pc.d=0xfea4c0;c.r.a.w=0xab00;c.r.b=0;c.r.x.w=0x1234;c.r.y.w=0x5678;c.r.s.w=0x1fc;c.mem[0x1fd]=0xff;c.mem[0x1fe]=0x7f;c.mem[0x1ff]=0;c.mem[0x1006]=marker;c.mem[0x7f4412]=option;c.writes=0;unsigned steps=0;while(c.r.pc.d!=0x8000&&steps++<30)c.instruction();unsigned expected=marker&128?((option&6)?option&~6:option|2):option;if(steps>=30||c.r.a.w!=(0xab00|expected)||c.r.x.w!=0x1234||c.r.y.w!=0x5678||c.r.s.w!=0x1ff||c.writes||c.r.p.c!=carry||!c.r.p.m||c.r.p.z!=(expected==0)||c.r.p.n!=bool(expected&128)){std::cerr<<option<<" "<<marker<<" "<<carry<<" failed\n";return 4;}count++;}std::cout<<count<<" cases passed: return/X/Y/SP/carry/M/N/Z, B accumulator preserved, no writes\n";}
