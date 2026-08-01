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
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    return rc, out

# Check the service
print("=== Systemd frontend service ===")
rc, out = run("cat /etc/systemd/system/factoryos-v2-frontend.service")
print(out)

# Check current server.js
print("\n=== Current server.js ===")
rc, out = run(f"head -5 {REMOTE_DIR}/frontend/server.js 2>/dev/null || echo 'NO FILE'")
print(out[:200])

# Check .next size
print("\n=== Current .next size ===")
rc, out = run(f"du -sh {REMOTE_DIR}/frontend/.next/ 2>/dev/null || echo 'NO DIR'")
print(out[:200])

# Check if standalone directory exists already
print("\n=== .next/standalone on server ===")
rc, out = run(f"ls -la {REMOTE_DIR}/frontend/.next/standalone/ 2>/dev/null || echo 'NO DIR'")
print(out[:300])

# Check disk space
print("\n=== Disk space ===")
rc, out = run("df -h / | tail -1")
print(out)

ssh.close()
