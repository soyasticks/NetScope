#pragma once
#include <chrono>
#include <cstdint>
#include <string>
namespace netscope {
enum class Protocol { tcp, udp };
struct Endpoint { std::string address; std::uint16_t port; Protocol protocol; };
struct Result { bool ok; std::string status; double elapsed_ms; std::string detail; };
// Numeric IPv4 only. UDP requires a cooperating echo server.
Result probe(const Endpoint&, std::chrono::milliseconds timeout);
}
