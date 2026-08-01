import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=15):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

# Database - better check
print("=== Database ===")
rc, out, err = run("psql -U factoryos_v2 -d factoryos_v2 -c '\\dt' 2>/dev/null | head -20")
if rc != 0:
    # try via postgres user
    rc, out, err = run("su - postgres -c \"psql -d factoryos_v2 -c '\\\\dt'\" 2>/dev/null | head -20")
print(out[:500])

# Check if migrations have been run
print("\n=== Migration status ===")
rc, out, err = run("cd /root/factoryos_v2 && python3 manage.py showmigrations 2>/dev/null | head -20")
print(out[:500] if out else "(failed)")

# Check v2 gunicorn
print("\n=== Gunicorn on port 8002 ===")
rc, out, err = run("ss -tlnp | grep 8002 2>/dev/null || netstat -tlnp 2>/dev/null | grep 8002")
print(f"  {'LISTENING: ' + out[:200] if out else 'NOT LISTENING'}")

# Check ps for v2 gunicorn
print("\n=== Gunicorn v2 process ===")
rc, out, err = run("ps aux | grep '8002\\|factoryos_v2' | grep -v grep", 10)
print(out[:300] if out else "(none found)")

# Check nginx config
print("\n=== Nginx config ===")
rc, out, err = run("cat /etc/nginx/sites-enabled/factoryos-v2 2>/dev/null || cat /etc/nginx/conf.d/factoryos-v2.conf 2>/dev/null")
print(out[:500])

ssh.close()
