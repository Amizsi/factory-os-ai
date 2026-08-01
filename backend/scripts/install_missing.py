import paramiko, time

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=120):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        rc = stdout.channel.recv_exit_status()
        return rc
    except:
        return -1

def capture(cmd, timeout=60):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode(errors='replace').strip()
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        return rc, out, err
    except Exception as e:
        return -1, str(e), ""

print("=== Installing missing npm packages ===\n")

# Install missing packages
missing = "react-hot-toast @tanstack/react-query @tanstack/react-table zustand react-hook-form @hookform/resolvers zod framer-motion recharts"
print(f"[1] Installing: {missing}")
rc, out, err = capture(f"cd {REMOTE_DIR}/frontend && npm install {missing} 2>&1", 300)
print(out[:1500] if out else "")
if err: print(f"E: {err[:500]}")

# Verify
print("\n[2] Verifying installation:")
for pkg in ["react-hot-toast", "@tanstack/react-query", "zustand"]:
    rc, out, err = capture(f"ls {REMOTE_DIR}/frontend/node_modules/{pkg}/package.json 2>/dev/null && echo 'OK' || echo 'MISSING'", 5)
    print(f"  {pkg}: {out}")

# Build
print("\n[3] Building Next.js...")
run(f"cd {REMOTE_DIR}/frontend && npx next build > {REMOTE_DIR}/frontend/build2.log 2>&1", 600)

# Check result
print("\n[4] Result:")
rc, out, err = capture(f"tail -15 {REMOTE_DIR}/frontend/build2.log", 15)
print(out)
rc, out, err = capture(f"ls {REMOTE_DIR}/frontend/.next/standalone/server.js 2>/dev/null && echo 'OK' || echo 'FAIL'", 5)
if 'OK' in out:
    print("\n✅ Build successful!")
    run("systemctl restart factoryos-v2-frontend", 30)
    time.sleep(5)
    rc, out, err = capture("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/ 2>/dev/null; echo ''", 10)
    print(f"\nhttp://87.107.146.212:9090/ -> HTTP {out}")
else:
    print("\n❌ Build failed")

ssh.close()
