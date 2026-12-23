#include "netscope/probe.hpp"
#include <stdexcept>
int main(){using namespace netscope;using namespace std::chrono_literals;for(auto ep:{Endpoint{"bad",80,Protocol::tcp},Endpoint{"127.0.0.1",0,Protocol::udp}}){try{probe(ep,100ms);return 1;}catch(const std::invalid_argument&){}}try{probe({"127.0.0.1",80,Protocol::tcp},0ms);return 1;}catch(const std::invalid_argument&){}return 0;}
