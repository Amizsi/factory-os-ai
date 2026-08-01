import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def capture(cmd, timeout=15):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode(errors='replace').strip()
        return out
    except:
        return ""

# Check v1's full package.json
print("=== V1 package.json ===")
out = capture("cat /root/factoryos/frontend/package.json", 10)
print(out)

# Check which packages are available in v1's node_modules but missing in v2
print("\n=== Checking specific packages in v1 node_modules ===")
pkgs = ["react-hot-toast", "@tanstack/react-query", "@tanstack/react-table", 
        "zustand", "react-hook-form", "@hookform/resolvers", "zod",
        "framer-motion", "recharts"]
for pkg in pkgs:
    out = capture(f"ls /root/factoryos/frontend/node_modules/{pkg}/package.json 2>/dev/null && echo 'OK' || echo 'MISSING'", 5)
    print(f"  {pkg}: {out}")

# Check if we can use v1's node_modules as a cache for npm
print("\n=== npm cache check ===")
out = capture("npm cache ls 2>&1 | head -5 || echo 'no cache'", 10)

# Check npm config
print("\n=== npm config ===")
out = capture("npm config list 2>&1 | head -20", 10)

ssh.close()
