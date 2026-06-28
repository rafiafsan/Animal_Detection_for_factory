import subprocess
import platform


def ping(ip):
    param = "-n" if platform.system().lower() == "windows" else "-c"

    result = subprocess.run(
        ["ping", param, "1", ip], stdout=subprocess.PIPE, stderr=subprocess.PIPE
    )
    return result.returncode == 0

ip = "192.168.x.x"

if ping(ip):
    print(f"{ip} is online")
else:
    print(f"{ip} is offline")
