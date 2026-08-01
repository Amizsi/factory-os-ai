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
        if out: print(out[:2000])
        if err: print(f"E: {err[:400]}")
        return rc, out
    except Exception as e:
        print(f"ERROR: {e}")
        return -1, ""

print("=== Fixing Frontend ===\n")

# 1. Remove and re-copy with correct flags
print("[1] Copying node_modules with symlinks preserved...")
run(f"rm -rf {REMOTE_DIR}/frontend/node_modules", 10)
# Use tar to copy (preserves symlinks better)
run(f"cd /root/factoryos/frontend && tar cf - node_modules | (cd {REMOTE_DIR}/frontend && tar xf -)", 120)

# 2. Check bin
print("\n[2] Checking .bin...")
run(f"ls {REMOTE_DIR}/frontend/node_modules/.bin/next 2>/dev/null && echo 'next found' || echo 'next not found'", 5)

# 3. Run npm rebuild (creates .bin shims)
print("\n[3] Running npm rebuild...")
run(f"cd {REMOTE_DIR}/frontend && npm rebuild 2>&1 | tail -10", 120)

# 4. Check again
print("\n[4] Checking .bin again...")
run(f"ls {REMOTE_DIR}/frontend/node_modules/.bin/next 2>/dev/null && echo 'next found' || echo 'still missing'", 5)

# 5. Try building
print("\n[5] Building...")
run(f"cd {REMOTE_DIR}/frontend && npx next build 2>&1", 600)

# 6. Check result
print("\n[6] Build status:")
run(f"ls -la {REMOTE_DIR}/frontend/.next/standalone/server.js 2>/dev/null && echo 'BUILD SUCCESS' || echo 'BUILD FAILED'", 5)

# If success, restart services
rc, out = run(f"ls {REMOTE_DIR}/frontend/.next/standalone/server.js 2>/dev/null || echo 'no'", 5)
if 'no' not in out:
    print("\n[7] Starting frontend service...")
    run("systemctl restart factoryos-v2-frontend 2>&1", 30)
    time.sleep(3)
    run("curl -s -o /dev/null -w '9090/: %{http_code}' http://127.0.0.1:9090/ 2>/dev/null; echo ''", 10)
    run("curl -s -o /dev/null -w '9090/admin: %{http_code}' http://127.0.0.1:9090/admin/ 2>/dev/null; echo ''", 10)
    print("\n✅ http://87.107.146.212:9090/ should be working!")
else:
    print("\n❌ Build failed. Check logs above.")
    # Show last build error lines
    run(f"cat {REMOTE_DIR}/frontend/.next/build-manifest.json 2>/dev/null | head -3 || echo 'no build at all'", 5)

ssh.close()
