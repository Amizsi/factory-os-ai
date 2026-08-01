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

print("=== tsconfig.json ===")
rc, out, err = run(f"cat {REMOTE_DIR}/frontend/tsconfig.json")
print(out[:2000])

print("\n=== next.config.js ===")
rc, out, err = run(f"cat {REMOTE_DIR}/frontend/next.config.js 2>/dev/null; cat {REMOTE_DIR}/frontend/next.config.mjs 2>/dev/null; cat {REMOTE_DIR}/frontend/next.config.ts 2>/dev/null")
print(out[:2000])

print("\n=== Build log full errors ===")
rc, out, err = run(f"grep -B2 -A2 'Module not found\\|Error\\|Failed' {REMOTE_DIR}/frontend/build3.log | head -60")
print(out[:3000])

# Check full src/app/(public) structure
print("\n=== src/app/(public) ===")
rc, out, err = run(f"find {REMOTE_DIR}/frontend/src/app/\\(public\\) -type f 2>/dev/null | sort")
print(out[:1000])

# Check login page
print("\n=== login/page.tsx imports ===")
rc, out, err = run(f"head -30 {REMOTE_DIR}/frontend/src/app/\\(public\\)/login/page.tsx")
print(out)

# Check admin page
print("\n=== admin/page.tsx imports ===")
rc, out, err = run(f"head -20 {REMOTE_DIR}/frontend/src/app/admin/page.tsx")
print(out)

ssh.close()
