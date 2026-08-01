import paramiko, os, time, base64

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"
NPM_DIR = "C:\\Users\\EXOLAP\\Desktop\\factoryos_v2\\npm_pkgs"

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

# 1. Upload tgz files
print("[1] Uploading npm packages...")
run(f"mkdir -p {REMOTE_DIR}/frontend/npm_pkgs", 5)
sftp = ssh.open_sftp()
for f in os.listdir(NPM_DIR):
    if f.endswith('.tgz'):
        local = os.path.join(NPM_DIR, f)
        sftp.put(local, f"{REMOTE_DIR}/frontend/npm_pkgs/{f}")
sftp.close()
print("  Uploaded!")

# 2. Create a temporary package.json with just missing deps, install from local files
print("\n[2] Installing packages from local files...")
run(f"cd {REMOTE_DIR}/frontend && npm install ./npm_pkgs/react-hook-form-*.tgz ./npm_pkgs/zod-*.tgz ./npm_pkgs/@hookform-resolvers-*.tgz ./npm_pkgs/@tanstack-react-query-*.tgz ./npm_pkgs/@tanstack-react-table-*.tgz ./npm_pkgs/zustand-*.tgz ./npm_pkgs/framer-motion-*.tgz ./npm_pkgs/recharts-*.tgz ./npm_pkgs/react-hot-toast-*.tgz ./npm_pkgs/tailwind-merge-*.tgz 2>&1", 300)

# 3. Verify
print("\n[3] Verifying packages:")
for pkg in ["react-hook-form", "zod", "@tanstack/react-query", "zustand", "framer-motion", "react-hot-toast", "recharts"]:
    rc, out, err = capture(f"ls {REMOTE_DIR}/frontend/node_modules/{pkg}/package.json 2>/dev/null && echo 'OK' || echo 'MISSING'", 5)
    print(f"  {pkg}: {out}")

# 4. Build
print("\n[4] Building Next.js...")
run(f"cd {REMOTE_DIR}/frontend && npx next build > {REMOTE_DIR}/frontend/build3.log 2>&1", 600)

# 5. Check result
print("\n[5] Build result:")
rc, out, err = capture(f"tail -10 {REMOTE_DIR}/frontend/build3.log", 10)
print(out if out else "(empty)")
rc, out, err = capture(f"ls {REMOTE_DIR}/frontend/.next/standalone/server.js 2>/dev/null && echo 'OK' || echo 'FAIL'", 5)
if 'OK' in out:
    print("\n✅ BUILD SUCCESS!")
    run("systemctl restart factoryos-v2-frontend", 30)
    time.sleep(5)
    rc, out, err = capture("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/ 2>/dev/null; echo ''", 10)
    print(f"http://87.107.146.212:9090/ -> HTTP {out}")
    rc, out, err = capture("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/admin/ 2>/dev/null; echo ''", 10)
    print(f"http://87.107.146.212:9090/admin/ -> HTTP {out}")
else:
    print("BUILD FAILED")
    rc, out, err = capture(f"grep 'Error\\|error\\|Failed' {REMOTE_DIR}/frontend/build3.log | head -10", 10)
    if out: print(out)

ssh.close()
