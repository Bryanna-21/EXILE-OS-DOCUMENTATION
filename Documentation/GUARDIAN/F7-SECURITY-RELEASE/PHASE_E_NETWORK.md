# Phase E — Network Inspection and Firewall

Phase E includes packet/protocol parsing, IPv4/IPv6 structures, TCP/UDP/ICMP handling, flow state, firewall policy, rate limiting and detection events.

Parser and policy components must be called by every actual ingress and egress path. F6 evidence does not establish a live NIC, network-stack or deployment firewall.

Required integration includes bounded parsing, IPv4/IPv6 parity, stateful flow lifecycle, fragment policy, anti-spoof rules, rate limiting, timeout/reclamation safety and malformed-packet tests. Verify inbound and outbound paths and ensure bypass interfaces do not exist.
