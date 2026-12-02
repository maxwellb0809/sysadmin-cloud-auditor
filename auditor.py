import argparse
import json
import os
import sys
from datetime import datetime
from checks.cloud import check_azure_environment
from checks.security import check_listening_ports, check_ssh_failed_logins
from checks.services import check_critical_permissions, check_services
from checks.system import check_system_resources


def write_log(message, log_path=os.path.join("reports", "auditor.log")):
    os.makedirs(os.path.dirname(log_path), exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(f"[{timestamp}] {message}\n")


def main():
    parser = argparse.ArgumentParser(
        description="SysAdmin & Cloud Auditor - Diagnóstico de host, seguridad y Azure."
    )
    parser.add_argument("--cpu", type=float, default=80.0, help="Umbral de alerta CPU (default: 80.0)")
    parser.add_argument("--ram", type=float, default=80.0, help="Umbral de alerta RAM (default: 80.0)")
    parser.add_argument("--disk", type=float, default=85.0, help="Umbral de alerta Disco (default: 85.0)")
    parser.add_argument("--services", nargs="+", default=None, help="Servicios a auditar")
    parser.add_argument("--azure-url", type=str, default=None, help="URL/endpoint de Azure (ej. Azure Function) a verificar")
    parser.add_argument("--log", action="store_true", help="Registra resumen en reports/auditor.log")
    parser.add_argument("--export", action="store_true", help="Guarda reporte completo JSON en reports/")
    args = parser.parse_args()

    print("\n" + "=" * 60)
    print(" SYSADMIN & CLOUD AUDITOR - REPORTE DE INFRAESTRUCTURA")
    print("=" * 60)

    sys_data = check_system_resources(
        cpu_thresh=args.cpu,
        ram_thresh=args.ram,
        disk_thresh=args.disk,
    )
    svc_data = check_services(args.services)
    perm_data = check_critical_permissions()
    ports_data = check_listening_ports()
    ssh_data = check_ssh_failed_logins()
    azure_data = check_azure_environment(endpoint_url=args.azure_url)

    print(f"\n[SISTEMA] Host: {sys_data['hostname']} | SO: {sys_data['os']} | Uptime: {sys_data['uptime_hours']}h")
    print(f" - CPU: {sys_data['cpu_percent']}% (umbral {args.cpu}%)")
    print(f" - RAM: {sys_data['ram_percent']}% ({sys_data['ram_used_gb']}/{sys_data['ram_total_gb']} GB, umbral {args.ram}%)")
    print(f" - Disco ({sys_data['disk_path']}): {sys_data['disk_percent']}% ({sys_data['disk_free_gb']} GB libres, umbral {args.disk}%)")

    has_issues = False

    if sys_data["alerts"]:
        has_issues = True
        print("\n[ALERTAS DE RECURSOS]")
        for alert in sys_data["alerts"]:
            print(f" - {alert}")

    print("\n[SERVICIOS]")
    for svc, status in svc_data.items():
        mark = "[OK]" if status in ("active", "running") else f"[{status.upper()}]"
        print(f" - {svc:<14}: {mark}")

    print("\n[PERMISOS Y PRIVILEGIOS]")
    for target, info in perm_data.items():
        if "current" in info:
            state = "OK" if info["secure"] else f"REVISAR (Actual: {info['current']}, Esperado: {info['expected']})"
            print(f" - {target:<22}: {state}")
        else:
            print(f" - {target:<22}: {info.get('status')}")

    print("\n[PUERTOS EN ESCUCHA (TOP 15)]")
    for item in ports_data:
        print(f" - Puerto {item['port']:<6} en {item['bind_ip']}")

    print("\n[SEGURIDAD SSH]")
    if "total_failed_attempts" in ssh_data:
        print(f" - Intentos fallidos recientes: {ssh_data['total_failed_attempts']}")
        if ssh_data["top_attacker_ips"]:
            print(f" - Top IPs: {ssh_data['top_attacker_ips']}")
    else:
        print(f" - {ssh_data.get('status')}")

    print("\n[CLOUD / AZURE]")
    print(f" - Azure CLI instalado: {'Sí' if azure_data['azure_cli_installed'] else 'No'}")
    print(f" - Variables de entorno Azure: {len(azure_data['azure_env_vars_detected'])} detectadas")
    ep = azure_data["endpoint_check"]
    if ep:
        if ep.get("reachable"):
            print(f" - Endpoint Azure ({ep['url']}): HTTP {ep['status_code']} en {ep['response_ms']} ms")
        else:
            has_issues = True
            print(f" - Endpoint Azure ({ep['url']}): FALLO ({ep.get('error')})")

    summary_line = (
        f"Host={sys_data['hostname']} CPU={sys_data['cpu_percent']}% "
        f"RAM={sys_data['ram_percent']}% DISK={sys_data['disk_percent']}% "
        f"STATUS={'ALERT' if has_issues else 'OK'}"
    )

    if args.log:
        write_log(summary_line)
        print("\n[LOG] Registro añadido a reports/auditor.log")

    if args.export:
        os.makedirs("reports", exist_ok=True)
        filename = os.path.join("reports", f"audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
        report = {
            "timestamp": datetime.now().isoformat(),
            "system": sys_data,
            "services": svc_data,
            "permissions": perm_data,
            "listening_ports": ports_data,
            "ssh_security": ssh_data,
            "azure": azure_data,
        }
        with open(filename, "w", encoding="utf-8") as f:
            json.dump(report, f, indent=4)
        print(f"[EXPORTADO] Reporte JSON guardado en: {filename}")

    exit_code = 1 if has_issues else 0
    print(f"[EXIT CODE] {exit_code}")
    print("=" * 60 + "\n")
    sys.exit(exit_code)


if __name__ == "__main__":
    main()