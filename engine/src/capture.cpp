#include "netscope/traffic.hpp"
#include <pcap/pcap.h>
#include <chrono>
#include <csignal>
#include <iostream>
#include <memory>
#include <cmath>
#include <thread>
using namespace netscope;
volatile std::sig_atomic_t stopping=0;
void stop(int){stopping=1;}
int main(int argc,char** argv){
 try {
 if(argc!=3){std::cerr<<"Usage: netscope_capture INTERFACE HIGH_TRAFFIC_BPS\n";return 2;}
 size_t pos=0;double threshold=std::stod(argv[2],&pos);if(pos!=std::string(argv[2]).size()||!std::isfinite(threshold)||threshold<=0)throw std::runtime_error("Invalid threshold");
 char err[PCAP_ERRBUF_SIZE]{};std::unique_ptr<pcap_t,decltype(&pcap_close)> p(pcap_open_live(argv[1],128,0,100,err),pcap_close);if(!p)throw std::runtime_error(err);
 int link=pcap_datalink(p.get());if(link!=1&&link!=113&&link!=276&&link!=12)throw std::runtime_error("Unsupported link type");
 if(pcap_setnonblock(p.get(),1,err)<0)throw std::runtime_error(err);
 std::signal(SIGINT,stop);std::signal(SIGTERM,stop);
 using clock=std::chrono::steady_clock;auto start=clock::now();Traffic t;bool high=false;
 while(!stopping){
 for(int i=0;i<256&&!stopping;++i){pcap_pkthdr* h=nullptr;const unsigned char* data=nullptr;int r=pcap_next_ex(p.get(),&h,&data);if(r==0)break;if(r<0)throw std::runtime_error(pcap_geterr(p.get()));t.add(decode(data,h->caplen,link),h->len);}
 auto now=clock::now();double seconds=std::chrono::duration<double>(now-start).count();if(seconds>=1){double rate=t.bps(seconds);bool incident=rate>threshold&&!high;high=rate>threshold;
 auto stamp=std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::system_clock::now().time_since_epoch()).count();
 std::cout<<"{\"type\":\"traffic\",\"timestamp_ms\":"<<stamp<<",\"window_seconds\":"<<seconds<<",\"packets\":"<<t.total.packets<<",\"bytes\":"<<t.total.bytes<<",\"bps\":"<<rate<<",\"tcp_packets\":"<<t.tcp.packets<<",\"udp_packets\":"<<t.udp.packets<<",\"other_packets\":"<<t.other.packets<<",\"flow_overflow_packets\":"<<t.overflow<<",\"flows\":[";
 bool first=true;for(auto& [f,c]:t.flows){if(!first)std::cout<<',';first=false;std::cout<<"{\"src\":\""<<f.src<<"\",\"dst\":\""<<f.dst<<"\",\"protocol\":\""<<f.protocol<<"\",\"sport\":"<<f.sport<<",\"dport\":"<<f.dport<<",\"packets\":"<<c.packets<<",\"bytes\":"<<c.bytes<<'}';}
 std::cout<<"],\"incidents\":[";if(incident)std::cout<<"{\"type\":\"high_traffic\",\"severity\":\"warning\",\"timestamp_ms\":"<<stamp<<",\"bps\":"<<rate<<",\"threshold_bps\":"<<threshold<<",\"explanation\":\"Observed traffic exceeded configured threshold\"}";std::cout<<"]}"<<std::endl;t=Traffic{};start=now;}
 std::this_thread::sleep_for(std::chrono::milliseconds(5));}
 return 0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
}
