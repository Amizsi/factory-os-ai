import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

# Check node_modules for essential packages
print("=== Essential node_modules ===")
for pkg in ["next", "react", "react-dom", "lucide-react", "clsx", "date-fns", "tailwindcss", "typescript"]:
    rc, out, err = run(f"ls -d {REMOTE_DIR}/frontend/node_modules/{pkg} 2>/dev/null && echo 'OK' || echo 'MISSING'")
    print(f"  {pkg}: {out}")

# Check .next/cache or any npm issue
print("\n=== .next directory ===")
rc, out, err = run(f"ls -la {REMOTE_DIR}/frontend/.next/ 2>/dev/null | head -10")
print(out[:500])

# Check npm cache and config
print("\n=== npm config ===")
rc, out, err = run(f"npm config list 2>/dev/null | head -20")
print(out[:500])

# Try running npx with verbose
print("\n=== npx next build --verbose output ===")
rc, out, err = run(f"cd {REMOTE_DIR}/frontend && npx next --version 2>&1")
print(out[:200])

# Check if there's a .babelrc or postcss config issue
print("\n=== Config files ===")
rc, out, err = run(f"ls -la {REMOTE_DIR}/frontend/postcss.config.* {REMOTE_DIR}/frontend/tailwind.config.* 2>/dev/null")
print(out[:500])

# Try direct tsx file check
print("\n=== Can node resolve the files? ===")
rc, out, err = run(f"node -e \"require.resolve('@/lib/api', {{paths:['{REMOTE_DIR}/frontend']}})\" 2>&1")
print(f"  require.resolve: {out[:200]}")

# Check package-lock.json
print("\n=== package-lock.json exists? ===")
rc, out, err = run(f"ls -la {REMOTE_DIR}/frontend/package-lock.json 2>/dev/null || echo 'NO'")
print(out[:100])

# Check if we need to run `npm install` for the core deps
print("\n=== Attempting npm install (core deps only, no net) ===")
rc, out, err = run(f"cd {REMOTE_DIR}/frontend && npm install --prefer-offline --no-audit --no-fund 2>&1", timeout=120)
print(out[:1000])
print(err[:500])

ssh.close()
