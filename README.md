# 🛡️ SysAdmin & Cloud Auditor CLI

Herramienta modular de línea de comandos (CLI) desarrollada en **Python** para auditar la salud de sistemas operativos (**Linux / Windows**), servicios críticos, exposición de puertos, seguridad básica y conectividad/entorno en **Microsoft Azure**.

Diseñada con enfoque en **Infraestructura, Administración de Sistemas y Automatización**, soporta umbrales de alerta configurables, generación de logs históricos, exportación estructurada en formato `JSON` y códigos de salida estándar (`0` / `1`) para integración en tareas programadas (`cron`) o pipelines.

---

## 🚀 Características Principales

* **📊 Monitoreo de Recursos (`checks/system.py`):** Inspección de uso de CPU, memoria RAM, espacio en disco y *uptime* del host con alertas automáticas basadas en umbrales personalizados.
* **⚙️ Auditoría de Servicios y Privilegios (`checks/services.py`):**
  * **Linux:** Verificación de servicios activos mediante `systemctl` (`ssh`, `cron`, `ufw`, `docker`, etc.) y validación de permisos en archivos críticos (`/etc/passwd`, `/etc/shadow`, `/etc/ssh/sshd_config`).
  * **Windows:** Inspección de servicios del sistema operativo (`Dnscache`, `WinDefend`, `wuauserv`, `EventLog`) y auditoría del contexto de privilegios de ejecución.
* **🔒 Seguridad y Red Local (`checks/security.py`):** Detección de puertos abiertos en estado `LISTEN` y análisis de intentos fallidos de autenticación SSH (`/var/log/auth.log` en servidores Linux).
* **☁️ Integración Cloud / Azure (`checks/cloud.py`):** Detección de variables de entorno de Azure, verificación de instalación de Azure CLI (`az`) y monitoreo de disponibilidad y latencia HTTP/HTTPS hacia endpoints cloud (como *Azure Functions* o *App Services*).
* **📁 Reportes y Automatización (`auditor.py`):** Registro de eventos en `reports/auditor.log`, exportación detallada en `JSON` y manejo de *Exit Codes* (`0` = saludable, `1` = alerta o fallo).

---

## 🛠️ Tecnologías y Herramientas

* **Lenguaje:** Python 3.10+
* **Librerías:** `psutil` (métricas multiplataforma de sistema, procesos y red) + librería estándar (`argparse`, `json`, `subprocess`, `urllib`, `socket`, `re`).
* **Sistemas Operativos Soportados:** Linux (Ubuntu/Debian) y Windows 10/11.
* **Cloud:** Microsoft Azure (verificación de entorno, CLI y endpoints HTTP).

---

## 📂 Estructura del Proyecto

```text
sysadmin-cloud-auditor/
├── auditor.py              # Punto de entrada CLI (argumentos, reportes y exit codes)
├── checks/
│   ├── __init__.py
│   ├── system.py           # Métricas de hardware, disco y umbrales
│   ├── services.py         # Estado de servicios y permisos críticos
│   ├── security.py         # Puertos en escucha y análisis de logs SSH
│   └── cloud.py            # Verificación de entorno y endpoints de Azure
├── reports/                # Directorio de salida para logs y reportes JSON
├── requirements.txt        # Dependencias del proyecto
├── .gitignore
└── README.md

⚡ Instalación y Uso
1. Clonar el repositorio e instalar dependencias
git clone [https://github.com/maxwellb0809/sysadmin-cloud-auditor.git](https://github.com/maxwellb0809/sysadmin-cloud-auditor.git)
cd sysadmin-cloud-auditor
pip install -r requirements.txt

2. Ejecutar auditoría básica
python auditor.py

3. Ejecutar con umbrales personalizados, monitoreo Azure y exportación
python auditor.py --cpu 75 --ram 80 --disk 85 --azure-url [https://tu-app.azurewebsites.net](https://tu-app.azurewebsites.net) --log --export

4. Ejecución en servidores Linux (con permisos para logs y archivos de sistema)
sudo python3 auditor.py --services ssh cron ufw docker --log --export


🖥️ Ejemplo de Salida en Consola
============================================================
 SYSADMIN & CLOUD AUDITOR - REPORTE DE INFRAESTRUCTURA
============================================================

[SISTEMA] Host: DESKTOP-QEGACTR | SO: Windows 11 | Uptime: 142.69h
 - CPU: 18.7% (umbral 75.0%)
 - RAM: 35.8% (11.32/31.61 GB, umbral 80.0%)
 - Disco (C:\): 31.2% (654.88 GB libres, umbral 85.0%)

[SERVICIOS]
 - Dnscache      : [OK]
 - WinDefend     : [OK]
 - wuauserv      : [STOPPED]
 - EventLog      : [OK]

[PERMISOS Y PRIVILEGIOS]
 - Windows_Admin_Context : OK

[PUERTOS EN ESCUCHA (TOP 15)]
 - Puerto 135    en 0.0.0.0
 - Puerto 445    en 0.0.0.0
 - Puerto 3306   en 0.0.0.0

[CLOUD / AZURE]
 - Azure CLI instalado: No
 - Variables de entorno Azure: 0 detectadas

[LOG] Registro añadido a reports/auditor.log
[EXPORTADO] Reporte JSON guardado en: reports\audit_20261202_104326.json
[EXIT CODE] 0
============================================================

👤 Autor
Max Perez — Estudiante de Ingeniería de Software enfocado en Infraestructura Cloud, Linux y Automatización.


