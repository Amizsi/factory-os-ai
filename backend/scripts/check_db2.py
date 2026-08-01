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

# Database connection
print("=== DB connection test ===")
rc, out, err = run("PGPASSWORD=factoryos_prod_2024 psql -U factoryos_v2 -h localhost -d factoryos_v2 -c 'SELECT 1 as test;' 2>&1")
print(f"  {out[:200]}")

# Check tables
print("\n=== Tables in database ===")
rc, out, err = run("PGPASSWORD=factoryos_prod_2024 psql -U factoryos_v2 -h localhost -d factoryos_v2 -c \"SELECT table_name FROM information_schema.tables WHERE table_schema='public';\" 2>&1")
print(out[:500])

# Check django manage.py
print("\n=== Django manage.py check ===")
rc, out, err = run("cd /root/factoryos_v2 && /root/factoryos_v2/venv/bin/python3 manage.py check 2>&1 | head -20")
print(f"  rc={rc}: {out[:500] if out else '(empty)'}")
if err: print(f"  err: {err[:500]}")

# Check if .env is sourced properly 
print("\n=== .env vars ===")
rc, out, err = run("cd /root/factoryos_v2 && set -a && source .env && set +a && env | grep -E 'DB_|SECRET|DJANGO' | head -10")
print(out[:300] if out else "(empty)")

# Check venv
print("\n=== Venv check ===")
rc, out, err = run("/root/factoryos_v2/venv/bin/python3 -c 'import django; print(django.VERSION); import psycopg2; print(\"psycopg2 OK\")' 2>&1")
print(out[:200])

ssh.close()
