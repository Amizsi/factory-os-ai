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
    except Exception as e:
        print(f"ERROR: {e}")
        return -1

def run_capture(cmd, timeout=120):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode(errors='replace').strip()
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        return rc, out, err
    except Exception as e:
        return -1, str(e), ""

# Build and capture output to file
print("[1] Building Next.js (output to log)...")
run(f"cd {REMOTE_DIR}/frontend && npx next build > {REMOTE_DIR}/frontend/build.log 2>&1", 600)

# Read build log
print("\n[2] Build log (last 30 lines):")
rc, out, err = run_capture(f"tail -30 {REMOTE_DIR}/frontend/build.log", 10)
if out: print(out)
if err: print(f"E: {err}")

# Check result
print("\n[3] Build artifacts:")
rc, out, err = run_capture(f"ls -la {REMOTE_DIR}/frontend/.next/standalone/server.js 2>/dev/null && echo 'EXISTS' || echo 'NO'", 5)
if 'EXISTS' in out:
    print("  ✅ Build successful!")
    # Restart frontend
    print("\n[4] Restarting frontend service...")
    run("systemctl restart factoryos-v2-frontend", 30)
    time.sleep(5)
    
    # Test
    print("\n[5] Testing endpoints:")
    rc, out, err = run_capture("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/ 2>/dev/null; echo ''", 10)
    print(f"  http://87.107.146.212:9090/       -> HTTP {out}")
    rc, out, err = run_capture("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/admin/ 2>/dev/null; echo ''", 10)
    print(f"  http://87.107.146.212:9090/admin/ -> HTTP {out}")
    rc, out, err = run_capture("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/api/docs/ 2>/dev/null; echo ''", 10)
    print(f"  http://87.107.146.212:9090/api/docs/ -> HTTP {out}")
else:
    print("  ❌ Build failed!")
    rc, out, err = run_capture(f"head -50 {REMOTE_DIR}/frontend/build.log", 10)
    if out: print(f"\nFirst 50 lines of log:\n{out}")

ssh.close()
