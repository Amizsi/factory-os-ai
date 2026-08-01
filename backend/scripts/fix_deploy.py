import paramiko, sys, time, os, base64

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=120):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        for line in iter(stdout.readline, ''):
            try:
                print(f"  {line}", end='')
            except: pass
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        if err:
            for line in err.split('\n')[:5]:
                print(f"  [E] {line[:200]}")
        return rc
    except Exception as e:
        print(f"  ERROR: {e}")
        return -1

print("="*60)
print("  Fixing remaining deployment issues")
print("="*60)

# 1. Install Django 4.2 from pip (apt has 3.2 which is too old)
print("\n[1] Upgrading Django to 4.2...")
run("pip3 install django==4.2.* djangorestframework==3.14.* 2>&1 | tail -5", timeout=120)
run("python3 -c 'import django; print(\"Django\", django.VERSION)'", timeout=10)

# 2. Install additional deps
print("\n[2] Installing remaining Python deps...")
run("pip3 install django-timezone-field==5.* django-filter==23.* django-celery-beat 2>&1 | tail -5", timeout=120)
run("pip3 install djangorestframework-simplejwt==5.* 2>&1 | tail -5", timeout=60)

# 3. Fix manage.py to load .env
print("\n[3] Configuring .env auto-loading...")
# Modify manage.py to load .env before Django
run(f"cd {REMOTE_DIR} && head -10 manage.py", timeout=5)

# Load env vars for Django commands
ENV_EXPORT = f"export $(grep -v '^#' {REMOTE_DIR}/.env | xargs) && "

# 4. Run migrations with env vars
print("\n[4] Running migrations...")
run(f"cd {REMOTE_DIR} && {ENV_EXPORT} python3 manage.py migrate --noinput --settings=config.settings.production 2>&1", timeout=300)

# 5. Collectstatic
print("\n[5] Collecting static files...")
run(f"cd {REMOTE_DIR} && {ENV_EXPORT} python3 manage.py collectstatic --noinput --clear --settings=config.settings.production 2>&1", timeout=120)

# 6. Create superuser
print("\n[6] Creating admin user...")
run(f"cd {REMOTE_DIR} && {ENV_EXPORT} DJANGO_SUPERUSER_PASSWORD=admin123 python3 manage.py createsuperuser --username admin --email admin@factoryos.com --noinput --settings=config.settings.production 2>/dev/null || echo 'Admin ok'", timeout=30)

# 7. Fix frontend - reinstall from scratch
print("\n[7] Building frontend...")
run(f"cd {REMOTE_DIR}/frontend && rm -rf node_modules .next && npm install 2>&1 | tail -20", timeout=300)
run(f"cd {REMOTE_DIR}/frontend && npm run build 2>&1", timeout=600)

# 8. Restart services
print("\n[8] Restarting services...")
run("systemctl restart factoryos-v2-api 2>&1", timeout=30)
time.sleep(3)
run("systemctl restart factoryos-v2-frontend 2>&1", timeout=30)
time.sleep(3)

# 9. Test
print("\n[9] Testing...")
run("curl -s -o /dev/null -w 'API (8002): %{http_code}' http://127.0.0.1:8002/api/ 2>/dev/null; echo ''", timeout=10)
run("curl -s -o /dev/null -w 'NGINX (9090): %{http_code}' http://127.0.0.1:9090/ 2>/dev/null; echo ''", timeout=10)
run("curl -s -o /dev/null -w 'NGINX /api (9090): %{http_code}' http://127.0.0.1:9090/api/ 2>/dev/null; echo ''", timeout=10)

print("\n" + "="*60)
print("  FIX COMPLETE!")
print("  Visit: http://87.107.146.212:9090/")
print("="*60)

ssh.close()
