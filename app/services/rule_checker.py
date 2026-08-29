"""Deterministic checks over supplied Cisco-style evidence."""
from __future__ import annotations

import re


def _finding(kind: str, detail: str, severity: str = "High") -> dict[str, str]:
    return {"type": kind, "detail": detail, "severity": severity}


def check_duplicate_ips(show_outputs: str) -> list[dict[str, str]]:
    ips = re.findall(r"(?:IP(?: address)?|address)\s*[:=]?\s*(\d{1,3}(?:\.\d{1,3}){3})", show_outputs, re.I)
    return [_finding("Duplicate IP", f"IP address {ip} appears more than once") for ip in set(ips) if ips.count(ip) > 1]


def check_wrong_subnet_masks(show_outputs: str) -> list[dict[str, str]]:
    findings = []
    for ip, mask in re.findall(r"(\d{1,3}(?:\.\d{1,3}){3})\s+(\d{1,3}(?:\.\d{1,3}){3})", show_outputs):
        if ip.startswith("192.168.") and mask not in {"255.255.255.0", "255.255.0.0"}:
            findings.append(_finding("Wrong subnet mask", f"{ip} uses suspicious mask {mask}"))
    return findings


def check_gateway_mismatch(show_outputs: str) -> list[dict[str, str]]:
    if re.search(r"default gateway.*(?:mismatch|wrong|invalid)|gateway mismatch", show_outputs, re.I):
        return [_finding("Gateway mismatch", "Supplied evidence identifies a default gateway mismatch")]
    return []


def check_interface_down(show_outputs: str) -> list[dict[str, str]]:
    matches = re.findall(r"(\S+)\s+\S+\s+(administratively down|down)\s+(down|administratively down)", show_outputs, re.I)
    return [_finding("Interface down", f"Interface {name} is {state}") for name, state, _ in matches]


def check_missing_vlan(show_outputs: str) -> list[dict[str, str]]:
    requested = re.findall(r"(?:VLAN|vlan)\s+(\d+)\s+(?:missing|not found|does not exist)", show_outputs, re.I)
    return [_finding("Missing VLAN", f"VLAN {vlan} is absent from the supplied configuration") for vlan in requested]


def check_missing_routes(show_outputs: str) -> list[dict[str, str]]:
    networks = re.findall(r"(?:route|network)\s+(\d{1,3}(?:\.\d{1,3}){3}/\d+)\s+(?:missing|not present)", show_outputs, re.I)
    return [_finding("Missing route", f"Route to {network} is not present") for network in networks]


def run_rule_checker(show_outputs: str) -> list[dict[str, str]]:
    if not show_outputs.strip():
        return [_finding("Input warning", "No show-command output supplied", "Medium")]
    checks = [check_duplicate_ips, check_wrong_subnet_masks, check_gateway_mismatch,
              check_interface_down, check_missing_vlan, check_missing_routes]
    return [item for check in checks for item in check(show_outputs)]
