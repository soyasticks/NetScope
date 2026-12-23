
#pragma once
#include "probe.hpp"
#include <vector>
namespace netscope {
struct Incident { std::string type, severity, explanation; };
struct Detector {
 unsigned failures=0, disconnects=0; bool was_ok=false, known=false; double baseline=0;
 std::vector<Incident> update(const Result& r) {
  std::vector<Incident> out;
  if(!r.ok){ ++failures; if(known&&was_ok){++disconnects; out.push_back({"interruption","warning","Previously reachable endpoint failed"});}
   if(failures==1)out.push_back({r.status=="timeout"?"timeout":"connection_failure","warning",r.detail});
   if(failures==3)out.push_back({"unresponsive","critical","Three consecutive failed probes"});
   if(known&&was_ok&&disconnects%3==0)out.push_back({"repeated_disconnections","warning","Three additional observed interruptions"});
  }else{ failures=0; if(baseline>0&&r.elapsed_ms>baseline*3&&r.elapsed_ms>baseline+20)out.push_back({"latency_spike","warning","Latency exceeds three times baseline and 20 ms increase"}); baseline=baseline==0?r.elapsed_ms:baseline*.9+r.elapsed_ms*.1; }
  known=true;was_ok=r.ok;return out;
 }
};
}
