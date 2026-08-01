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
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:2000])
        if err: print(f"E: {err[:300]}")
    except Exception as e:
        print(f"ERROR: {e}")

# Debug frontend
print("=== Frontend Debug ===")
run("node --version", 5)
run("npm --version", 5)
run(f"ls -la {REMOTE_DIR}/frontend/node_modules/.bin/next 2>/dev/null || echo 'no next bin'", 5)
run(f"ls {REMOTE_DIR}/frontend/node_modules/next 2>/dev/null | head -5 || echo 'no next module'", 5)
run(f"which next", 5)
run(f"cd {REMOTE_DIR}/frontend && node -e \"console.log(require.resolve('next/package.json'))\" 2>&1", 10)
run(f"ls {REMOTE_DIR}/frontend/node_modules/.bin/ | head -20", 5)
run(f"cat {REMOTE_DIR}/frontend/package.json | head -20", 5)
run(f"npm ls next 2>&1 | head -5", 10)
run(f"cd {REMOTE_DIR}/frontend && npm install --prefer-offline 2>&1 | head -20", 120)

ssh.close()
