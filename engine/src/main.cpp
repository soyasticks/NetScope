#include "netscope/probe.hpp"
#include <iostream>
#include <charconv>
#include <stdexcept>
int number(const char* s,int max){int n=0;std::string v(s);auto [p,e]=std::from_chars(v.data(),v.data()+v.size(),n);if(e!=std::errc{}||p!=v.data()+v.size()||n<1||n>max)throw std::invalid_argument("invalid numeric argument");return n;}
int main(int argc,char** argv){
 try {if(argc!=5)throw std::invalid_argument("usage: netscope_probe tcp|udp IPv4 port timeout_ms");
 std::string proto=argv[1];if(proto!="tcp"&&proto!="udp")throw std::invalid_argument("invalid protocol");
 auto r=netscope::probe({argv[2],static_cast<std::uint16_t>(number(argv[3],65535)),proto=="tcp"?netscope::Protocol::tcp:netscope::Protocol::udp},std::chrono::milliseconds(number(argv[4],60000)));
 std::cout<<"status="<<r.status<<" elapsed_ms="<<r.elapsed_ms<<" detail="<<r.detail<<'\n';return r.ok?0:1;
 }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
}
