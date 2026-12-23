#pragma once
#include <cstdint>
#include <cstddef>
#include <map>
#include <string>
#include <optional>
#include <arpa/inet.h>
namespace netscope {
struct Flow { std::string src,dst,protocol; unsigned sport=0,dport=0; auto operator<=>(const Flow&) const = default; };
inline unsigned be16(const unsigned char* p){return (unsigned(p[0])<<8)|p[1];}
// Ethernet (1), Linux cooked v1 (113), v2 (276), raw IP (12).
inline std::optional<Flow> decode(const unsigned char* p, size_t n,int link){
 size_t off=0; unsigned type=0;
 if(link==1){if(n<14)return {};off=14;type=be16(p+12);while(type==0x8100||type==0x88a8){if(n<off+4)return {};type=be16(p+off+2);off+=4;}}
 else if(link==113){if(n<16)return {};off=16;type=be16(p+14);}
 else if(link==276){if(n<20)return {};off=20;type=be16(p);}
 else if(link==12){if(!n)return {};type=(p[0]>>4)==4?0x800:0;}
 else return {};
 if(type!=0x800||n<off+20||(p[off]>>4)!=4)return {};
 size_t ihl=(p[off]&15)*4; if(ihl<20||n<off+ihl||be16(p+off+2)<ihl)return {};
 char a[INET_ADDRSTRLEN],b[INET_ADDRSTRLEN]; inet_ntop(AF_INET,p+off+12,a,sizeof a);inet_ntop(AF_INET,p+off+16,b,sizeof b);
 unsigned proto=p[off+9]; Flow f{a,b,proto==6?"tcp":proto==17?"udp":"other"};
 if((proto==6||proto==17)&&!(be16(p+off+6)&0x1fff)&&n>=off+ihl+4&&be16(p+off+2)>=ihl+4){f.sport=be16(p+off+ihl);f.dport=be16(p+off+ihl+2);}return f;
}
struct Count {uint64_t packets=0,bytes=0;};
struct Traffic {Count total,tcp,udp,other; std::map<Flow,Count> flows; uint64_t overflow=0;
 void add(const std::optional<Flow>& f,unsigned bytes){auto inc=[&](Count& c){++c.packets;c.bytes+=bytes;};inc(total);inc(!f?other:f->protocol=="tcp"?tcp:f->protocol=="udp"?udp:other);if(f){auto it=flows.find(*f);if(it!=flows.end())inc(it->second);else if(flows.size()<1024)inc(flows[*f]);else ++overflow;}}
 double bps(double seconds) const{return seconds>0?8.0*total.bytes/seconds:0;}
};
}
