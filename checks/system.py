import platform
import time
import psutil


def check_system_resources(cpu_thresh=80.0, ram_thresh=80.0, disk_thresh=85.0):
    cpu_usage = psutil.cpu_percent(interval=1)
    memory = psutil.virtual_memory()
    root_path = "C:\\" if platform.system() == "Windows" else "/"
    disk = psutil.disk_usage(root_path)
    uptime_hours = round((time.time() - psutil.boot_time()) / 3600, 2)

    alerts = []
    if cpu_usage >= cpu_thresh:
        alerts.append(f"CPU alta: {cpu_usage}% (umbral {cpu_thresh}%)")
    if memory.percent >= ram_thresh:
        alerts.append(f"RAM alta: {memory.percent}% (umbral {ram_thresh}%)")
    if disk.percent >= disk_thresh:
        alerts.append(f"Disco ({root_path}) alto: {disk.percent}% (umbral {disk_thresh}%)")

    return {
        "hostname": platform.node(),
        "os": f"{platform.system()} {platform.release()}",
        "uptime_hours": uptime_hours,
        "cpu_percent": cpu_usage,
        "ram_percent": memory.percent,
        "ram_used_gb": round(memory.used / (1024 ** 3), 2),
        "ram_total_gb": round(memory.total / (1024 ** 3), 2),
        "disk_path": root_path,
        "disk_percent": disk.percent,
        "disk_free_gb": round(disk.free / (1024 ** 3), 2),
        "alerts": alerts,
    }