#include "netscope/traffic.hpp"
#include <iostream>
using namespace netscope;
int main(){unsigned char p[42]{};p[12]=8;p[14]=0x45;p[17]=28;p[23]=17;p[26]=127;p[29]=1;p[30]=127;p[33]=1;p[34]=0x1f;p[35]=0x90;p[37]=53;auto f=decode(p,sizeof p,1);if(!f||f->sport!=8080||f->dport!=53||f->protocol!="udp"||decode(p,10,1))return 1;Traffic t;t.add(f,42);t.add({},60);if(t.total.packets!=2||t.udp.bytes!=42||t.other.bytes!=60||t.bps(2)!=408||t.flows.size()!=1)return 2;for(unsigned i=0;i<1100;++i){f->sport=i;t.add(f,42);}if(t.flows.size()!=1024||!t.overflow)return 3;std::cout<<"traffic tests passed\n";}
