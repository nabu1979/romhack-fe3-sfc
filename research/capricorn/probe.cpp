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
int main(int argc,char**argv){if(argc!=2)return 2;std::ifstream f(argv[1],std::ios::binary);std::vector<unsigned char>b((std::istreambuf_iterator<char>(f)),{});if(b.size()!=4194304)return 3;CPU c;for(unsigned i=0;i<0x8000;i++)c.mem[0x038000+i]=b[0x18000+i];
 unsigned a,z,d,e,y,initial;while(std::cin>>a>>z>>d>>e>>y>>initial){c.power();c.r.e=0;c.r.p=0x00;c.r.pc.d=0x03bd75;c.r.b=3;c.r.x.w=0x1234;c.r.y.w=y;c.r.s.w=0x1fd;c.mem[0x1fe]=0xff;c.mem[0x1ff]=0x7f;c.mem[0x15]=initial;c.mem[0x16]=0;c.mem[0x7f4428]=a;c.mem[0x7f4429]=z;c.mem[0x7f442a]=d;c.mem[0x7f442b]=e;c.mem[0x7f442c]=0;c.cycles=0;c.writes=0;c.outside=false;
 unsigned steps=0;while(c.r.pc.d!=0x038000&&steps++<500)c.instruction();if(steps>=500)return 4;
 std::cout<<(int)(int16_t)(c.mem[0x15]|c.mem[0x16]<<8)<<" "<<c.cycles<<" "<<steps<<" "<<c.r.x.w<<" "<<c.r.y.w<<" "<<c.r.s.w<<" "<<(unsigned)c.r.p<<" "<<c.outside<<"\n";}
}
