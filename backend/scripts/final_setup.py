import paramiko, time

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=60):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

# Test API first
print("=== API health check ===")
rc, out, err = run("curl -s http://127.0.0.1:8002/api/docs/ 2>/dev/null | head -3")
print(f"  /api/docs/: {'OK' if out else 'NO RESPONSE'}")

# Run migrations
print("\n=== Running migrations ===")
rc, out, err = run("cd /root/factoryos_v2 && set -a && source .env && set +a && /root/factoryos_v2/venv/bin/python3 manage.py migrate --noinput 2>&1", 180)
print(f"  rc={rc}")
print(out[:1000])
if err: print(f"  err: {err[:300]}")

# Check tables
print("\n=== Tables in database ===")
rc, out, err = run("PGPASSWORD=factoryos_prod_2024 psql -U factoryos_v2 -h localhost -d factoryos_v2 -c \"SELECT table_name FROM information_schema.tables WHERE table_schema='public';\" 2>&1")
print(out[:500])

# Create superuser
print("\n=== Creating superuser ===")
rc, out, err = run(r"""cd /root/factoryos_v2 && set -a && source .env && set +a && /root/factoryos_v2/venv/bin/python3 -c "
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@factoryos.com', 'admin123')
    print('admin created')
else:
    print('admin already exists')
" 2>&1""", 30)
print(out[:200])

# Restart API
print("\n=== Restarting API ===")
run("systemctl restart factoryos-v2-api", 10)
time.sleep(3)

# Test login
print("\n=== Testing login ===")
rc, out, err = run("curl -s -X POST http://127.0.0.1:9090/api/auth/login/ -H 'Content-Type: application/json' -d '{\"email\":\"admin@factoryos.com\",\"password\":\"admin123\"}' 2>/dev/null", 15)
print(f"  Response: {out[:300]}")

# Test admin page
print("\n=== Testing admin ===")
rc, out, err = run("curl -s -L -c /tmp/cookies.txt -b /tmp/cookies.txt -X POST http://127.0.0.1:8002/admin/login/ -H 'Content-Type: application/x-www-form-urlencoded' -d 'username=admin&password=admin123&next=/admin/' 2>/dev/null -o /dev/null -w '%{http_code}'", 15)
print(f"  Admin login: HTTP {out}")

# Final endpoint checks
print("\n=== Final endpoint tests via Nginx ===")
for path in ["/", "/login", "/admin/", "/api/docs/", "/api/auth/login/"]:
    rc, out, err = run(f"curl -s -o /dev/null -w '%{{http_code}}' http://87.107.146.212:9090{path} 2>/dev/null", 10)
    print(f"  {path}: HTTP {out}")

ssh.close()
