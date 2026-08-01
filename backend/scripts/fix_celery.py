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

# Fix 1: Copy celery from system python to venv
print("=== Copying celery to venv ===")
rc, out, err = run("cp -r /usr/lib/python3/dist-packages/celery /root/factoryos_v2/venv/lib/python3.10/site-packages/ 2>&1", 10)
print(f"  copy: rc={rc} {out[:200]}")

# Also copy dependencies
print("\n=== Copying celery dependencies ===")
for dep in ["billiard", "kombu", "vine", "click", "click_didyoumean", "click_repl", "click_plugins", "dateutil", "pytz"]:
    rc, out, err = run(f"ls /usr/lib/python3/dist-packages/{dep}* 2>/dev/null", 5)
    if out:
        run(f"cp -r /usr/lib/python3/dist-packages/{dep}* /root/factoryos_v2/venv/lib/python3.10/site-packages/ 2>/dev/null", 5)
        print(f"  {dep}: copied")

# Verify celery in venv
print("\n=== Verify celery ===")
rc, out, err = run("/root/factoryos_v2/venv/bin/python3 -c 'import celery; print(celery.__version__)' 2>&1")
print(f"  {out[:100]}")

# Try migrations with production settings (since wsgi uses production)
print("\n=== Run migrations (production) ===")
rc, out, err = run("cd /root/factoryos_v2 && set -a && source .env && set +a && /root/factoryos_v2/venv/bin/python3 manage.py migrate --noinput 2>&1", 180)
print(f"  rc={rc}")
print(out[:1500])
if err: print(f"  err: {err[:500]}")

# Check tables
print("\n=== Tables in database ===")
rc, out, err = run("PGPASSWORD=factoryos_prod_2024 psql -U factoryos_v2 -h localhost -d factoryos_v2 -c \"SELECT table_name FROM information_schema.tables WHERE table_schema='public';\" 2>&1")
print(out[:500])

# Create admin user  
print("\n=== Creating superuser ===")
rc, out, err = run(r"""cd /root/factoryos_v2 && set -a && source .env && set +a && /root/factoryos_v2/venv/bin/python3 -c "
import os; os.environ['DJANGO_SETTINGS_MODULE']='config.settings.production'
import django; django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@factoryos.com', 'admin123')
    print('admin created')
else:
    print('admin already exists')
" 2>&1""", 30)
print(out[:200])

ssh.close()
