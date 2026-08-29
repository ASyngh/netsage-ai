# Worked prompt examples

## Example 1: Interface shutdown
Evidence: `GigabitEthernet0/1 ... administratively down down`.
Diagnosis: identify an interface shutdown at Layer 1, cite that exact line, recommend `show interfaces gi0/1`, and require review.

## Example 2: Missing route
Evidence: routing table includes connected WAN networks but marks `route 172.16.9.0/24 missing`.
Diagnosis: identify the missing static route at Layer 3, cite the missing destination, recommend `show ip route`, and give a bounded remediation suggestion.

## Example 3: ACL blocking HTTPS
Evidence: ACL explicitly denies TCP/443 from the user VLAN to the server.
Diagnosis: identify ACL policy at Layer 4, cite the deny entry, recommend `show access-lists`, and never state that a change was made.
