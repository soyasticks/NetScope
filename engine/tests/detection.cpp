#include "netscope/detection.hpp"
#include <stdexcept>
using namespace netscope;
void check(bool b){if(!b)throw std::runtime_error("detection assertion failed");}
int main(){Detector d;check(d.update({true,"ok",1,""}).empty());check(d.update({true,"ok",100,""}).at(0).type=="latency_spike");check(d.update({false,"timeout",100,"deadline"}).size()==2);check(d.update({false,"timeout",100,"deadline"}).empty());check(d.update({false,"timeout",100,"deadline"}).at(0).type=="unresponsive");}
