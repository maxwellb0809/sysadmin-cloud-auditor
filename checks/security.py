import os
import platform
import re
from collections import Counter
import psutil


def check_listening_ports():
    listening = []
    for conn in psutil.net_connections(kind="inet"):
        if conn.status == "LISTEN":
            listening.append({
                "ip": conn.laddr.ip,
                "port": conn.laddr.port,
                "pid": conn.pid
            })
    # Ordenar por número de puerto y evitar duplicados
    unique_ports = sorted({(item["port"], item["ip"]) for item in listening})
    return [{"port": p, "bind_ip": ip} for p, ip in unique_ports[:15]]


def check_ssh_failed_logins(log_path="/var/log/auth.log", max_lines=500):
    if platform.system() != "Linux":
        return {"status": "skipped_on_windows (activo en servidores Linux)"}

    if not os.path.exists(log_path):
        return {"status": "log_not_found", "path": log_path}

    failed_ips = []
    ip_pattern = re.compile(r"Failed password.*from (\d+\.\d+\.\d+\.\d+)")

    try:
        with open(log_path, "r", encoding="utf-8", errors="ignore") as f:
            lines = f.readlines()[-max_lines:]
            for line in lines:
                match = ip_pattern.search(line)
                if match:
                    failed_ips.append(match.group(1))
    except PermissionError:
        return {"status": "permission_denied (ejecutar con sudo)"}

    counts = Counter(failed_ips)
    return {
        "total_failed_attempts": len(failed_ips),
        "top_attacker_ips": dict(counts.most_common(5)),
    }