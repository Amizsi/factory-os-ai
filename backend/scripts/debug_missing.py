import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=15):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode(errors='replace').strip()
        return out
    except Exception as e:
        return str(e)

# Check if src files exist
files = [
    "src/lib/api.ts",
    "src/stores/auth-store.ts",
    "src/components/ui/button.tsx",
    "src/components/ui/input.tsx",
    "src/components/ui",
    "src/stores",
    "src/lib",
]
for f in files:
    out = run(f"ls -la {REMOTE_DIR}/frontend/{f} 2>/dev/null || echo 'NOT FOUND'")
    print(f"  {f}: {'OK' if 'NOT FOUND' not in out else 'MISSING'}")

# Check missing npm packages
print("\n--- Missing npm packages ---")
pkgs = ["react-hot-toast", "lucide-react", "@tanstack/react-query", "zustand"]
for pkg in pkgs:
    out = run(f"ls {REMOTE_DIR}/frontend/node_modules/{pkg}/package.json 2>/dev/null || echo 'MISSING'")
    print(f"  {pkg}: {'OK' if 'MISSING' not in out else 'NOT INSTALLED'}")

# Check tsconfig paths
print("\n--- tsconfig paths ---")
out = run(f"cat {REMOTE_DIR}/frontend/tsconfig.json | grep -A2 'paths'")
print(out)

ssh.close()
