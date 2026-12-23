#include "netscope/detection.hpp"
#include <arpa/inet.h>
#include <atomic>
#include <chrono>
#include <csignal>
#include <iostream>
#include <iomanip>
#include <mutex>
#include <thread>
#include <vector>
#include <charconv>
#include <sstream>
using namespace netscope;
using namespace std::chrono_literals;
static_assert(std::atomic<bool>::is_always_lock_free); std::atomic<bool> stopped=false;
void stop(int){stopped=1;}
std::mutex output;
std::string quote(const std::string& s){std::ostringstream o;o<<'"';for(unsigned char c:s){if(c=='"'||c=='\\')o<<'\\'<<c;else if(c<32)o<<"\\u00"<<std::hex<<std::setw(2)<<std::setfill('0')<<int(c)<<std::dec;else o<<c;}o<<'"';return o.str();}
int num(std::string s,int max){int n=0;auto [p,e]=std::from_chars(s.data(),s.data()+s.size(),n);if(e!=std::errc{}||p!=s.data()+s.size()||n<1||n>max)throw std::invalid_argument("invalid number");return n;}
int main(int argc,char** argv){try{
 if(argc<6||(argc-3)%3!=0||argc>195)throw std::invalid_argument("usage: netscope_monitor interval_ms timeout_ms tcp|udp IPv4 port [tcp|udp IPv4 port ...]");
 int interval=num(argv[1],60000),timeout=num(argv[2],60000);std::vector<Endpoint> endpoints;
 for(int i=3;i<argc;i+=3){std::string p=argv[i];in_addr a{};if((p!="tcp"&&p!="udp")||inet_pton(AF_INET,argv[i+1],&a)!=1)throw std::invalid_argument("invalid endpoint");endpoints.push_back({argv[i+1],static_cast<uint16_t>(num(argv[i+2],65535)),p=="tcp"?Protocol::tcp:Protocol::udp});}
 std::signal(SIGINT,stop);std::signal(SIGTERM,stop);std::atomic<bool> failed=false;std::vector<std::jthread> workers;
 for(auto ep:endpoints)workers.emplace_back([&,ep](std::stop_token token){try{Detector detector;while(!stopped&&!token.stop_requested()&&!failed){auto start=std::chrono::steady_clock::now();auto r=probe(ep,std::chrono::milliseconds(timeout));auto events=detector.update(r);auto ts=std::chrono::duration_cast<std::chrono::milliseconds>(std::chrono::system_clock::now().time_since_epoch()).count();std::ostringstream line;line<<"{\"type\":\"probe\",\"timestamp_ms\":"<<ts<<",\"endpoint\":"<<quote(ep.address+":"+std::to_string(ep.port))<<",\"protocol\":"<<quote(ep.protocol==Protocol::tcp?"tcp":"udp")<<",\"status\":"<<quote(r.status)<<",\"elapsed_ms\":"<<r.elapsed_ms<<",\"latency_ms\":";if(r.ok)line<<r.elapsed_ms;else line<<"null";line<<",\"incidents\":[";bool first=true;for(auto& e:events){if(!first)line<<',';first=false;line<<"{\"type\":"<<quote(e.type)<<",\"severity\":"<<quote(e.severity)<<",\"explanation\":"<<quote(e.explanation)<<"}";}line<<"]}";{std::lock_guard lock(output);std::cout<<line.str()<<std::endl;if(!std::cout)throw std::runtime_error("telemetry output failed");}while(!stopped&&!token.stop_requested()&&!failed&&std::chrono::steady_clock::now()<start+std::chrono::milliseconds(interval))std::this_thread::sleep_for(20ms);}}catch(const std::exception& e){std::lock_guard lock(output);std::cerr<<e.what()<<'\n';failed=true;}});
 for(auto& w:workers) { w.join(); }
 return failed?1:0;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}}
