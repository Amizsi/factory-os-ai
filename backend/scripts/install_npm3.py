import paramiko, os

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=60):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

NPM_DIR = "C:\\Users\\EXOLAP\\Desktop\\factoryos_v2\\npm_pkgs"

# 1. Upload
print("[1] Uploading npm packages...")
run(f"mkdir -p {REMOTE_DIR}/frontend/npm_pkgs", 5)
sftp = ssh.open_sftp()
for f in os.listdir(NPM_DIR):
    if f.endswith('.tgz'):
        local = os.path.join(NPM_DIR, f)
        sftp.put(local, f"{REMOTE_DIR}/frontend/npm_pkgs/{f}")
sftp.close()
print("  Done.")

# 2. Directly extract all packages into node_modules
print("\n[2] Extracting packages directly into node_modules...")
node_mods = f"{REMOTE_DIR}/frontend/node_modules"
run(f"mkdir -p {node_mods}", 5)

# Map filenames to their target node_modules paths
# Need to check the internal structure of each tgz first
tgz_dir = f"{REMOTE_DIR}/frontend/npm_pkgs"

# For each tgz, extract and see what's inside (package/ directory)
# Then move contents to correct location
extract_cmds = [
    # Simple packages - extract to temp, find package dir, move to node_modules/pkg
    f"""cd {node_mods} && tar -xzf {tgz_dir}/react-hook-form-7.83.0.tgz -C {node_mods} 2>/dev/null; if [ -d package ]; then mv package react-hook-form; fi""",
    f"""cd {node_mods} && tar -xzf {tgz_dir}/zod-4.4.3.tgz -C {node_mods} 2>/dev/null; if [ -d package ]; then mv package zod; fi""",
    f"""cd {node_mods} && tar -xzf {tgz_dir}/zustand-5.0.14.tgz -C {node_mods} 2>/dev/null; if [ -d package ]; then mv package zustand; fi""",
    f"""cd {node_mods} && tar -xzf {tgz_dir}/framer-motion-12.43.0.tgz -C {node_mods} 2>/dev/null; if [ -d package ]; then mv package framer-motion; fi""",
    f"""cd {node_mods} && tar -xzf {tgz_dir}/react-hot-toast-2.6.0.tgz -C {node_mods} 2>/dev/null; if [ -d package ]; then mv package react-hot-toast; fi""",
    f"""cd {node_mods} && tar -xzf {tgz_dir}/recharts-3.10.1.tgz -C {node_mods} 2>/dev/null; if [ -d package ]; then mv package recharts; fi""",
    f"""cd {node_mods} && tar -xzf {tgz_dir}/tailwind-merge-3.6.0.tgz -C {node_mods} 2>/dev/null; if [ -d package ]; then mv package tailwind-merge; fi""",
    # Scoped packages
    f"""mkdir -p {node_mods}/@tanstack && cd {node_mods}/@tanstack && tar -xzf {tgz_dir}/tanstack-react-query-5.101.4.tgz -C {node_mods}/@tanstack 2>/dev/null; if [ -d package ]; then mv package react-query; fi""",
    f"""mkdir -p {node_mods}/@tanstack && cd {node_mods}/@tanstack && tar -xzf {tgz_dir}/tanstack-react-table-8.21.3.tgz -C {node_mods}/@tanstack 2>/dev/null; if [ -d package ]; then mv package react-table; fi""",
    f"""mkdir -p {node_mods}/@hookform && cd {node_mods}/@hookform && tar -xzf {tgz_dir}/hookform-resolvers-5.5.7.tgz -C {node_mods}/@hookform 2>/dev/null; if [ -d package ]; then mv package resolvers; fi""",
]

for cmd in extract_cmds:
    name = cmd.split("tgz")[0].split("/")[-1].split("-")[0] if "tanstack" not in cmd and "hookform" not in cmd else cmd.split("tgz")[0].split("/")[-1]
    rc, out, err = run(cmd, 30)
    status = "OK" if rc == 0 else f"FAIL({rc})"
    print(f"  {name}: {status}")

# 3. Verify
print("\n[3] Verifying packages:")
for pkg in ["react-hook-form", "zod", "@tanstack/react-query", "@tanstack/react-table", "@hookform/resolvers", "zustand", "framer-motion", "react-hot-toast", "recharts", "tailwind-merge"]:
    rc, out, err = run(f"ls {node_mods}/{pkg}/package.json 2>/dev/null && echo 'OK' || echo 'MISSING'", 5)
    print(f"  {pkg}: {out}")

# 4. Build
print("\n[4] Building Next.js...")
run(f"cd {REMOTE_DIR}/frontend && npx next build > build3.log 2>&1", 600)

# 5. Check result
print("\n[5] Build result:")
rc, out, err = run(f"tail -20 {REMOTE_DIR}/frontend/build3.log", 10)
print(out)
rc, out, err = run(f"ls -la {REMOTE_DIR}/frontend/.next/standalone/server.js 2>/dev/null && echo 'OK' || echo 'FAIL'", 5)
if 'OK' in out:
    print("\n✅ BUILD SUCCESS!")
    run("systemctl restart factoryos-v2-frontend", 30)
    import time; time.sleep(5)
    rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/", 10)
    print(f"http://87.107.146.212:9090/ -> HTTP {out}")
else:
    print("\nBUILD FAILED")
    rc, out, err = run(f"grep -i 'error\\|failed' {REMOTE_DIR}/frontend/build3.log | tail -20", 10)
    if out: print(out)

ssh.close()
