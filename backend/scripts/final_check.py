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

# Database
print("=== PostgreSQL ===")
rc, out, err = run("su - postgres -c \"psql -d factoryos_v2 -c 'SELECT count(*) FROM information_schema.tables WHERE table_schema='\"'\"'public'\"'\"';'\" 2>/dev/null")
if not out: rc, out, err = run("psql -U factoryos_v2 -d factoryos_v2 -c 'SELECT count(*) FROM information_schema.tables WHERE table_schema='\"'\"'public'\"'\"';'\" 2>/dev/null")
print(f"  Tables: {out[:100]}")

# Django API
print("\n=== Django API ===")
rc, out, err = run("curl -s http://127.0.0.1:8002/api/docs/ 2>/dev/null | head -5")
print(f"  API /api/docs/: {'RESPONDS' if out else 'NO RESPONSE'}")
rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8002/api/auth/login/ 2>/dev/null", 10)
print(f"  API /api/auth/login/: HTTP {out}")
rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:8002/admin/ 2>/dev/null", 10)
print(f"  Django Admin: HTTP {out}")

# Frontend
print("\n=== Frontend ===")
rc, out, err = run("ss -tlnp | grep 3000 2>/dev/null && echo 'LISTENING' || echo 'NOT LISTENING'")
print(f"  Port 3000: {out}")
rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:3000/ 2>/dev/null", 10)
print(f"  Frontend local: HTTP {out}")

# Nginx
print("\n=== Nginx (external) ===")
rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://87.107.146.212:9090/ 2>/dev/null", 10)
print(f"  GET /: HTTP {out}")
rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://87.107.146.212:9090/login 2>/dev/null", 10)
print(f"  GET /login: HTTP {out}")
rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://87.107.146.212:9090/admin/ 2>/dev/null", 10)
print(f"  GET /admin/: HTTP {out}")
rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://87.107.146.212:9090/api/docs/ 2>/dev/null", 10)
print(f"  GET /api/docs/: HTTP {out}")

# Services
print("\n=== Systemd Services ===")
for svc in ["factoryos-v2-api", "factoryos-v2-frontend"]:
    rc, out, err = run(f"systemctl is-active {svc} 2>/dev/null", 5)
    print(f"  {svc}: {out}")

# Gunicorn processes
print("\n=== Gunicorn Processes ===")
rc, out, err = run("ps aux | grep gunicorn | grep -v grep", 10)
print(f"  {out[:300] if out else 'NONE'}")

ssh.close()
