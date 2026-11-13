// SPDX-License-Identifier: GPL-3.0-only
#include <emulator/emulator.hpp>
#include <fstream>
#include <iostream>
#include <vector>
#include <iterator>
#include <sstream>
#include <iomanip>
#define private public
#include <sfc/sfc.hpp>
#undef private
#undef platform
#undef internal
struct Host : Emulator::Platform {
 std::vector<uint8_t> rom,manifest;
 std::vector<uint8_t> ipl; std::ofstream pcm, trace;
 std::vector<uint16_t> pixels; unsigned width=0,height=0,frame=0,mask=0; std::string prefix;
 Host(const char* r,const char* m,const char* p,const char* firmware):prefix(p){std::ifstream a(r,std::ios::binary),b(m),c(firmware,std::ios::binary);ipl.assign(std::istreambuf_iterator<char>(c),{});rom.assign(std::istreambuf_iterator<char>(a),{});manifest.assign(std::istreambuf_iterator<char>(b),{});pcm.open(prefix+".pcm",std::ios::binary);trace.open(prefix+".trace");}
 auto load(uint id,string,string,vector<string>)->Load override{return {id,"NTSC"};}
 auto open(uint id,string name,vfs::file::mode mode,bool required)->shared_pointer<vfs::file> override {
 if(name=="ipl.rom")return vfs::memory::file::open(ipl.data(),ipl.size());
 if(name=="manifest.bml")return vfs::memory::file::open(manifest.data(),manifest.size());
 if(name=="program.rom")return vfs::memory::file::open(rom.data(),rom.size());
 if(required)std::cerr<<"missing "<<id<<" "<<name.data()<<"\n"; return {};}
 auto videoFrame(const uint16* p,uint pitch,uint w,uint h,uint scale)->void override {width=w;height=h;pixels.resize(w*h);for(unsigned y=0;y<h;y++)for(unsigned x=0;x<w;x++)pixels[y*w+x]=p[y*(pitch/2)+x];}
 auto audioFrame(const double* samples,uint channels)->void override {pcm.write((const char*)samples,channels*sizeof(double));}
 auto inputPoll(uint port,uint device,uint input)->int16 override {return port==0&&((mask>>input)&1);}
 void dump(){std::ofstream out(prefix+".ppm",std::ios::binary);out<<"P6\n"<<width<<" "<<height<<"\n255\n"; for(auto c:pixels){char p[3]={(char)(((c>>10)&31)*255/31),(char)(((c>>5)&31)*255/31),(char)((c&31)*255/31)};out.write(p,3);}
 std::ofstream w(prefix+".wram",std::ios::binary);w.write((char*)SuperFamicom::cpu.wram,131072);
 std::ofstream v(prefix+".vram",std::ios::binary);v.write((char*)SuperFamicom::ppu.vram.data,65536);
 std::ofstream c(prefix+".cgram",std::ios::binary); for(unsigned i=0;i<256;i++){uint16_t x=SuperFamicom::ppu.screen.cgram[i];c.write((char*)&x,2);}
 }
};
int main(int argc,char**argv){if(argc<7){std::cerr<<"ROM manifest prefix input state-or-dash IPL-file\n";return 2;}Host h(argv[1],argv[2],argv[3],argv[6]);if(h.ipl.size()!=64)return 7; Emulator::platform=&h;SuperFamicom::Interface core;
for(auto key:{"Hacks/Coprocessor/DelayedSync","Hacks/CPU/FastMath","Hacks/PPU/Fast","Hacks/DSP/Fast","Hacks/Hotfixes"})core.configure(key,"false");core.configure("Hacks/Entropy","None");if(!core.load())return 5;core.power();core.connect(0,SuperFamicom::ID::Device::Gamepad);
if(std::string(argv[5])!="-"){std::ifstream s(argv[5],std::ios::binary);std::vector<uint8_t>b((std::istreambuf_iterator<char>(s)),{});serializer z(b.data(),b.size());if(!core.unserialize(z)){std::cerr<<"state failed\n";return 6;}}
// Optional test-fixture-only WRAM writes, applied after loading the state.
// Text rows are hexadecimal offset (0..1ffff) and byte (0..ff).
if(argc>7){std::ifstream pokes(argv[7]);unsigned addr,val;while(pokes>>std::hex>>addr>>val){if(addr>=131072||val>255)return 8;SuperFamicom::cpu.wram[addr]=val;std::cerr<<"TEST FIXTURE WRAM "<<std::hex<<addr<<"="<<val<<"\n";}}
unsigned growthChecks=0;std::ofstream growth(h.prefix+".growth");
SuperFamicom::bus.map([&](uint addr,uint8)->uint8 {growthChecks++;auto &c=SuperFamicom::cpu;growth<<h.frame<<" "<<(unsigned)c.r.x.w<<" "<<(unsigned)c.r.y.w<<" "<<(unsigned)c.wram[0x14428+c.r.x.w]<<"\n";return h.rom[0x1bd89];},[](uint,uint8){},"03,83:bd89");
std::ifstream script(argv[4]);unsigned frames,mask;while(script>>frames>>mask){h.mask=mask;for(unsigned i=0;i<frames;i++){core.run();h.frame++;auto w=SuperFamicom::cpu.wram;h.trace<<std::dec<<h.frame<<" "<<std::hex<<(unsigned)w[0x7d3]<<" "<<(unsigned)w[0x8d4]<<" "<<(unsigned)w[0x8f0]<<" "<<(unsigned)w[0x1006]<<" "<<(unsigned)w[0x8ed]<<" "<<(unsigned)w[0x8f2]<<" "<<(unsigned)(w[0x125]+256*w[0x126])<<" "<<(unsigned)w[0x14412]<<"\n";if(argc>8 && std::stoul(argv[8])>0 && (h.frame+(argc>9?std::stoul(argv[9]):0))%std::stoul(argv[8])==0){auto base=h.prefix;h.prefix=base+"-frame"+std::to_string(h.frame);h.dump();h.prefix=base;}if(std::getenv("STOP_BEFORE_ENEMY") && w[0x7d3]==1 && w[0x8f0]==1 && w[0x8d4]==1)goto done;}} done: std::cerr<<"growth comparison reads "<<growthChecks<<"\n"; h.dump();auto state=core.serialize();std::ofstream out(h.prefix+".state",std::ios::binary);out.write((char*)state.data(),state.size());std::cout<<h.width<<"x"<<h.height<<" frames "<<h.frame<<" PC "<<std::hex<<(unsigned)SuperFamicom::cpu.r.pc.d<<"\n";core.unload();}


