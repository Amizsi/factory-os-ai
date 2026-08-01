import paramiko, os, time

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=120):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

NPM_DIR = "C:\\Users\\EXOLAP\\Desktop\\factoryos_v2\\npm_pkgs"

# 1. Upload all tgz files
print("[1] Uploading npm packages...")
run(f"mkdir -p {REMOTE_DIR}/frontend/npm_pkgs", 5)
sftp = ssh.open_sftp()
for f in os.listdir(NPM_DIR):
    if f.endswith('.tgz'):
        local = os.path.join(NPM_DIR, f)
        sftp.put(local, f"{REMOTE_DIR}/frontend/npm_pkgs/{f}")
sftp.close()
print("  Done uploading.")

# 2. Check files on server
print("\n[2] Files on server:")
rc, out, err = run(f"ls -la {REMOTE_DIR}/frontend/npm_pkgs/", 5)
print(out)

# 3. Install each package one by one
print("\n[3] Installing packages...")
packages = [
    "react-hook-form-7.83.0.tgz",
    "zod-4.4.3.tgz",
    "zustand-5.0.14.tgz",
    "framer-motion-12.43.0.tgz",
    "react-hot-toast-2.6.0.tgz",
    "recharts-3.10.1.tgz",
    "tailwind-merge-3.6.0.tgz",
    # scoped packages
    "tanstack-react-query-5.101.4.tgz",
    "tanstack-react-table-8.21.3.tgz",
    "hookform-resolvers-5.5.7.tgz",
]

for pkg in packages:
    print(f"  Installing {pkg}...")
    rc, out, err = run(f"cd {REMOTE_DIR}/frontend && npm install ./npm_pkgs/{pkg} 2>&1", 120)
    if rc != 0:
        print(f"    FAILED: {err[:200] if err else out[:200]}")
    else:
        print(f"    OK")

# 4. Verify
print("\n[4] Verifying packages:")
for pkg in ["react-hook-form", "zod", "@tanstack/react-query", "@tanstack/react-table", "@hookform/resolvers", "zustand", "framer-motion", "react-hot-toast", "recharts", "tailwind-merge"]:
    rc, out, err = run(f"ls {REMOTE_DIR}/frontend/node_modules/{pkg}/package.json 2>/dev/null && echo 'OK' || echo 'MISSING'", 5)
    print(f"  {pkg}: {out}")

# 5. Build
print("\n[5] Building Next.js...")
run(f"cd {REMOTE_DIR}/frontend && npx next build > build3.log 2>&1", 600)

# 6. Check result
print("\n[6] Build result:")
rc, out, err = run(f"tail -20 {REMOTE_DIR}/frontend/build3.log", 10)
print(out)
rc, out, err = run(f"ls -la {REMOTE_DIR}/frontend/.next/standalone/server.js 2>/dev/null && echo 'OK' || echo 'FAIL'", 5)
if 'OK' in out:
    print("\n✅ BUILD SUCCESS!")
    run("systemctl restart factoryos-v2-frontend", 30)
    time.sleep(5)
    rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/", 10)
    print(f"http://87.107.146.212:9090/ -> HTTP {out}")
    rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/admin/", 10)
    print(f"http://87.107.146.212:9090/admin/ -> HTTP {out}")
else:
    print("BUILD FAILED")
    rc, out, err = run(f"grep -i 'error\\|failed' {REMOTE_DIR}/frontend/build3.log | tail -20", 10)
    if out: print(out)

ssh.close()
