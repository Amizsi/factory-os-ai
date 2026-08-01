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
        out = stdout.read().decode(errors='replace').strip()
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:3000])
        if err: print(f"E: {err[:500]}")
        return rc, out
    except Exception as e:
        print(f"ERROR: {e}")
        return -1, ""

print("=== Building Frontend ===\n")

# 1. Copy node_modules from v1
print("[1] Copying node_modules from v1...")
run(f"rm -rf {REMOTE_DIR}/frontend/node_modules", 10)
run(f"cp -r /root/factoryos/frontend/node_modules {REMOTE_DIR}/frontend/", 60)

# 2. Ensure .bin files are executable
print("\n[2] Fixing permissions...")
run(f"chmod +x {REMOTE_DIR}/frontend/node_modules/.bin/* 2>/dev/null; echo 'done'", 10)

# 3. Run npm install (to update any missing deps)
print("\n[3] Running npm install...")
run(f"cd {REMOTE_DIR}/frontend && npm install 2>&1 | tail -15", 300)

# 4. Build
print("\n[4] Building Next.js...")
run(f"cd {REMOTE_DIR}/frontend && npx next build 2>&1", 600)

# 5. Check build result
print("\n[5] Checking build...")
run(f"ls -la {REMOTE_DIR}/frontend/.next/standalone/server.js 2>/dev/null && echo 'BUILD OK' || echo 'BUILD FAILED'", 10)

# If build succeeded, restart frontend service
rc, _ = run(f"ls {REMOTE_DIR}/frontend/.next/standalone/server.js 2>/dev/null && echo 'exists' || echo 'no'", 5)
if 'exists' in _:
    print("\n[6] Build successful! Restarting services...")
    run("systemctl restart factoryos-v2-frontend 2>&1", 30)
    time.sleep(3)
    run("curl -s -o /dev/null -w 'NGINX 9090: %{http_code}' http://127.0.0.1:9090/ 2>/dev/null; echo ''", 10)
else:
    print("\n[6] Build failed. Checking error logs...")
    run(f"cat {REMOTE_DIR}/frontend/.next/build-manifest.json 2>/dev/null | head -5 || echo 'no build output'", 10)

print("\n=== Frontend fix complete ===")
ssh.close()
