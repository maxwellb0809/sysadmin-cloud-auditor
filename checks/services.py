import os
import platform
import subprocess
import psutil


def check_services(service_list=None):
    os_name = platform.system()
    results = {}

    if os_name == "Linux":
        services = service_list or ["ssh", "cron", "ufw", "docker"]
        for svc in services:
            try:
                proc = subprocess.run(
                    ["systemctl", "is-active", svc],
                    capture_output=True, text=True, timeout=3
                )
                status = proc.stdout.strip()
                results[svc] = status if status else "inactive"
            except Exception as e:
                results[svc] = f"error ({e})"

    elif os_name == "Windows":
        services = service_list or ["Dnscache", "WinDefend", "wuauserv", "EventLog"]
        for svc in services:
            try:
                s = psutil.win_service_get(svc)
                results[svc] = s.status()
            except psutil.NoSuchProcess:
                results[svc] = "not-found"
            except Exception as e:
                results[svc] = f"error ({e})"

    return results


def check_critical_permissions():
    os_name = platform.system()
    audit = {}

    if os_name == "Linux":
        critical_files = {
            "/etc/passwd": "644",
            "/etc/shadow": "640",
            "/etc/ssh/sshd_config": "600",
        }
        for filepath, expected_perm in critical_files.items():
            if os.path.exists(filepath):
                mode = oct(os.stat(filepath).st_mode)[-3:]
                audit[filepath] = {
                    "current": mode,
                    "expected": expected_perm,
                    "secure": int(mode) <= int(expected_perm),
                }
            else:
                audit[filepath] = {"status": "not_found"}
    else:
        # En Windows verificamos si el script corre con privilegios elevados
        try:
            import ctypes
            is_admin = bool(ctypes.windll.shell32.IsUserAnAdmin())
        except Exception:
            is_admin = False
        audit["Windows_Admin_Context"] = {
            "current": "Admin" if is_admin else "Standard_User",
            "expected": "Standard_User (Menor Privilegio)",
            "secure": not is_admin,
        }

    return audit