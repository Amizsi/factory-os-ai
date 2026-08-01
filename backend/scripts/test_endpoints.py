import paramiko, time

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
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

# Restart service
print("Restarting service...")
run("systemctl daemon-reload", 10)
run("systemctl restart factoryos-v2-frontend", 10)
time.sleep(5)

# Check status (non-unicode chars)
print("Service status:")
rc, out, err = run("systemctl is-active factoryos-v2-frontend", 5)
print(f"  active: {out}")

# Check listening port
print("\nListening on port 3000:")
rc, out, err = run("ss -tlnp | grep 3000 || netstat -tlnp 2>/dev/null | grep 3000", 10)
print(f"  {out[:200] if out else 'NOT LISTENING'}")

# Test endpoints
print("\nTesting endpoints:")
for path, desc in [("/", "root"), ("/login", "login"), ("/admin/", "admin"), ("/api/docs/", "api docs")]:
    rc, out, err = run(f"curl -s -o /dev/null -w '%{{http_code}}' http://127.0.0.1:9090{path}", 10)
    print(f"  {desc} ({path}) -> HTTP {out}")

# Check service logs
print("\nService logs (last 10 lines):")
rc, out, err = run("journalctl -u factoryos-v2-frontend --no-pager -n 10 2>/dev/null", 10)
print(out[:500] if out else "(empty)")

ssh.close()
