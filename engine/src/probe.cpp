#include "netscope/probe.hpp"
#include <arpa/inet.h>
#include <sys/socket.h>
#include <poll.h>
#include <unistd.h>
#include <cerrno>
#include <cstring>
#include <array>
#include <algorithm>
#include <limits>
#include <random>
#include <stdexcept>
namespace netscope {
namespace {
using Clock = std::chrono::steady_clock;
struct Socket { int fd; explicit Socket(int value):fd(value){} ~Socket(){if(fd>=0) close(fd);} Socket(const Socket&)=delete; Socket& operator=(const Socket&)=delete; };
int wait_ready(int fd, short events, Clock::time_point deadline) {
    for (;;) {
        auto remaining=std::chrono::ceil<std::chrono::milliseconds>(deadline-Clock::now()).count();
        if(remaining<=0) return 0;
        pollfd p{fd,events,0};
        int rc=poll(&p,1,static_cast<int>(std::min<long long>(remaining,std::numeric_limits<int>::max())));
        if(rc<0 && errno==EINTR) continue;
        return rc;
    }
}
}
Result probe(const Endpoint& ep, std::chrono::milliseconds timeout) {
    sockaddr_in addr{}; addr.sin_family=AF_INET; addr.sin_port=htons(ep.port);
    if(ep.port==0 || timeout.count()<=0 || timeout>std::chrono::minutes(1) || inet_pton(AF_INET,ep.address.c_str(),&addr.sin_addr)!=1) throw std::invalid_argument("numeric IPv4, nonzero port and timeout 1..60000 ms required");
    const auto start=Clock::now(), deadline=start+timeout;
    auto result=[&](bool ok,std::string status,std::string detail){return Result{ok,std::move(status),std::chrono::duration<double,std::milli>(Clock::now()-start).count(),std::move(detail)};};
    auto error=[&](int e){return result(false,e==ECONNREFUSED?"refused":"socket_error",std::strerror(e));};
    auto timed=[&]{return result(false,"timeout","probe deadline expired");};
    Socket s(socket(AF_INET,(ep.protocol==Protocol::tcp?SOCK_STREAM:SOCK_DGRAM)|SOCK_NONBLOCK|SOCK_CLOEXEC,0));
    if(s.fd<0) return error(errno);
    if(connect(s.fd,reinterpret_cast<sockaddr*>(&addr),sizeof(addr))<0){
        if(errno!=EINPROGRESS && errno!=EINTR) return error(errno);
        int rc=wait_ready(s.fd,POLLOUT,deadline); if(rc==0)return timed(); if(rc<0)return error(errno);
        int e=0; socklen_t len=sizeof(e); if(getsockopt(s.fd,SOL_SOCKET,SO_ERROR,&e,&len)<0)return error(errno); if(e)return error(e);
    }
    if(ep.protocol==Protocol::tcp)return result(true,"ok","TCP handshake completed");
    std::array<unsigned char,16> token{}; std::random_device rng; for(auto& b:token)b=static_cast<unsigned char>(rng());
    for(;;){
        if(Clock::now()>=deadline)return timed();
        auto n=send(s.fd,token.data(),token.size(),MSG_NOSIGNAL);
        if(n==static_cast<ssize_t>(token.size()))break;
        if(n>=0)return result(false,"socket_error","short UDP send");
        if(errno==EINTR)continue;
        if(errno!=EAGAIN && errno!=EWOULDBLOCK)return error(errno);
        int rc=wait_ready(s.fd,POLLOUT,deadline);if(rc==0)return timed();if(rc<0)return error(errno);
    }
    for(;;){
        int rc=wait_ready(s.fd,POLLIN,deadline);if(rc==0)return timed();if(rc<0)return error(errno);
        std::array<unsigned char,17> buf{};auto n=recv(s.fd,buf.data(),buf.size(),0);
        if(n<0){if(errno==EINTR||errno==EAGAIN||errno==EWOULDBLOCK)continue;return error(errno);}
        if(n==static_cast<ssize_t>(token.size())&&std::equal(token.begin(),token.end(),buf.begin()))return result(true,"ok","matching UDP echo received");
    }
}
}
