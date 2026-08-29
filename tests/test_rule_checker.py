from app.services.rule_checker import run_rule_checker


def kinds(text): return {item["type"] for item in run_rule_checker(text)}


def test_duplicate_ip_detection(): assert "Duplicate IP" in kinds("IP address 10.1.1.1\nIP address 10.1.1.1")
def test_wrong_mask_detection(): assert "Wrong subnet mask" in kinds("192.168.1.10 255.0.0.0")
def test_gateway_mismatch(): assert "Gateway mismatch" in kinds("default gateway mismatch")
def test_interface_down(): assert "Interface down" in kinds("Gi0/1 unassigned YES administratively down down")
def test_missing_vlan(): assert "Missing VLAN" in kinds("VLAN 30 missing")
def test_missing_route(): assert "Missing route" in kinds("route 10.10.0.0/16 missing")
