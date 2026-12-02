import os
import shutil
import time
import urllib.error
import urllib.request


def check_azure_environment(endpoint_url=None, timeout=4.0):
    azure_env_vars = [
        var for var in os.environ
        if "AZURE" in var.upper() or "WEBSITE_SITE_NAME" in var.upper()
    ]
    az_cli_path = shutil.which("az")

    result = {
        "azure_env_vars_detected": azure_env_vars,
        "azure_cli_installed": bool(az_cli_path),
        "azure_cli_path": az_cli_path,
        "endpoint_check": None,
    }

    if endpoint_url:
        if not endpoint_url.startswith(("http://", "https://")):
            endpoint_url = "https://" + endpoint_url

        start = time.perf_counter()
        req = urllib.request.Request(
            endpoint_url,
            headers={"User-Agent": "SysAdmin-Auditor-AzureCheck/1.0"},
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
                result["endpoint_check"] = {
                    "url": endpoint_url,
                    "reachable": True,
                    "status_code": resp.status,
                    "response_ms": elapsed_ms,
                }
        except urllib.error.HTTPError as e:
            elapsed_ms = round((time.perf_counter() - start) * 1000, 2)
            result["endpoint_check"] = {
                "url": endpoint_url,
                "reachable": True,
                "status_code": e.code,
                "response_ms": elapsed_ms,
            }
        except Exception as e:
            result["endpoint_check"] = {
                "url": endpoint_url,
                "reachable": False,
                "error": str(e),
            }

    return result