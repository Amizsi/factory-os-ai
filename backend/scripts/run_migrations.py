import paramiko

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

# Run migrations
print("=== Running migrations ===")
rc, out, err = run("cd /root/factoryos_v2 && set -a && source .env && set +a && /root/factoryos_v2/venv/bin/python3 manage.py migrate --noinput 2>&1", 120)
print(f"  rc={rc}")
print(out[:2000])
if err: print(f"  err: {err[:500]}")

# Check tables now
print("\n=== Tables after migrate ===")
rc, out, err = run("PGPASSWORD=factoryos_prod_2024 psql -U factoryos_v2 -h localhost -d factoryos_v2 -c \"SELECT table_name FROM information_schema.tables WHERE table_schema='public';\" 2>&1")
print(out[:500])

# Collect static files
print("\n=== Collecting static files ===")
rc, out, err = run("cd /root/factoryos_v2 && set -a && source .env && set +a && /root/factoryos_v2/venv/bin/python3 manage.py collectstatic --noinput 2>&1", 60)
print(f"  rc={rc}: {out[:500]}")

# Create superuser if not exists
print("\n=== Creating admin user ===")
rc, out, err = run("cd /root/factoryos_v2 && set -a && source .env && set +a && echo \"from django.contrib.auth import get_user_model; User = get_user_model(); User.objects.create_superuser('admin', 'admin@factoryos.com', 'admin123') if not User.objects.filter(username='admin').exists() else print('admin already exists')\" | /root/factoryos_v2/venv/bin/python3 manage.py shell 2>&1", 30)
print(f"  {out[:300]}")

# Restart API
print("\n=== Restarting API service ===")
run("systemctl restart factoryos-v2-api", 10)

# Test login endpoint
print("\n=== Testing login ===")
rc, out, err = run("curl -s -X POST http://127.0.0.1:8002/api/auth/login/ -H 'Content-Type: application/json' -d '{\"email\":\"admin@factoryos.com\",\"password\":\"admin123\"}' 2>/dev/null", 15)
print(f"  Response: {out[:200]}")

ssh.close()
