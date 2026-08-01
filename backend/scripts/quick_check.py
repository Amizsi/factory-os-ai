import paramiko, time

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=20):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode(errors='replace').strip()
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:1000])
        if err: print(f"E: {err[:300]}")
        return rc, out
    except Exception as e:
        print(f"ERROR: {e}")
        return -1, ""

# Quick status check
print("=== Status ===")
run("systemctl is-active factoryos-v2-api factoryos-v2-frontend", 5)
run("curl -s -o /dev/null -w 'API: %{http_code}' http://127.0.0.1:8002/api/docs/ 2>/dev/null; echo ''", 5)
run("curl -s -o /dev/null -w '9090: %{http_code}' http://127.0.0.1:9090/ 2>/dev/null; echo ''", 5)
run("ls /root/factoryos_v2/frontend/node_modules/.package-lock.json 2>/dev/null && echo 'node_modules exists' || echo 'no node_modules'", 5)
run("ls /root/factoryos_v2/frontend/.next/BUILD_ID 2>/dev/null && echo '.next built' || echo 'not built'", 5)
run("ls /root/factoryos_v2/venv/bin/python 2>/dev/null && echo 'venv exists' || echo 'no venv'", 5)
run("ps aux | grep 'gunicorn.*8002' | grep -v grep | head -2", 5)
run("ps aux | grep 'node.*server' | grep -v grep | head -2", 5)

# Test npm registry access quickly
print("\n--- NPM test ---")
run("timeout 10 npm ping 2>&1 | head -3 || echo 'npm ping failed'", 15)

# Check if can use v1's node_modules
print("\n--- V1 frontend check ---")
run("ls /root/factoryos/frontend/node_modules/next/package.json 2>/dev/null && head -3 /root/factoryos/frontend/node_modules/next/package.json", 5)
run("ls /root/factoryos/frontend/.next/BUILD_ID 2>/dev/null && echo 'v1 built' || echo 'v1 not built'", 5)

ssh.close()
