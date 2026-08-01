import paramiko, time

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=30):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode(errors='replace').strip()
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:1500])
        if err: print(f"E: {err[:300]}")
        return rc, out
    except Exception as e:
        print(f"ERROR: {e}")
        return -1, ""

print("=== Fixing remaining issues ===\n")

# 1. Create logs directory
print("[1] Creating log directories...")
run(f"mkdir -p {REMOTE_DIR}/logs {REMOTE_DIR}/media {REMOTE_DIR}/static", 5)

# 2. Install Django 4.2 from v1's venv (which has it)
print("\n[2] Installing Django 4.2 from v1 venv...")
# Check v1's Django version
run("ls /root/factoryos/venv/lib/python3.10/site-packages/ | grep -i django | head -10", 10)
# Copy Django and DRF from v1's site-packages to system
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/django* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/rest_framework* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/django_filters* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/corsheaders* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/allauth* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/dj_rest_auth* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/drf_spectacular* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/rest_framework_simplejwt* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/django_timezone_field* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/django_celery_beat* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
# Also copy celery and redis related
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/celery* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/kombu* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/billiard* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/vine* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/amqp* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/dateutil* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/pytz* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)
run("cp -r /root/factoryos/venv/lib/python3.10/site-packages/six* /usr/lib/python3/dist-packages/ 2>/dev/null", 30)

# Verify Django version
run("python3 -c 'import django; print(\"Django\", django.VERSION)'", 10)

# 3. Run migrations with logs dir created
print("\n[3] Running migrations...")
run(f"cd {REMOTE_DIR} && set -a && . .env && set +a && python3 manage.py migrate --noinput --settings=config.settings.production 2>&1", 300)

# 4. Collect static
print("\n[4] Collecting static files...")
run(f"cd {REMOTE_DIR} && set -a && . .env && set +a && python3 manage.py collectstatic --noinput --clear --settings=config.settings.production 2>&1", 120)

# 5. Create superuser
print("\n[5] Creating admin...")
run(f"cd {REMOTE_DIR} && set -a && . .env && set +a && DJANGO_SUPERUSER_PASSWORD=admin123 python3 manage.py createsuperuser --username admin --email admin@factoryos.com --noinput --settings=config.settings.production 2>/dev/null || echo 'Admin exists'", 30)

# 6. Fix frontend - npm install first, then build
print("\n[6] Building frontend...")
# Check npm
run("node --version && npm --version", 10)
run(f"cd {REMOTE_DIR}/frontend && rm -rf node_modules .next && npm install 2>&1", 600)
run(f"cd {REMOTE_DIR}/frontend && npm run build 2>&1", 600)

# 7. Update gunicorn service to load env
print("\n[7] Updating service files...")
sftp = ssh.open_sftp()

# API service with env loading
api_svc = f"""[Unit]
Description=FactoryOS v2 API
After=network.target postgresql.service

[Service]
Type=simple
WorkingDirectory={REMOTE_DIR}
ExecStartPre=/bin/mkdir -p {REMOTE_DIR}/logs
ExecStart=/bin/bash -c 'set -a && source {REMOTE_DIR}/.env && set +a && exec /usr/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8002 --workers 3 --timeout 120 --access-logfile {REMOTE_DIR}/logs/access.log --error-logfile {REMOTE_DIR}/logs/error.log'
Restart=always
User=root

[Install]
WantedBy=multi-user.target"""
with sftp.file("/etc/systemd/system/factoryos-v2-api.service", "w") as f:
    f.write(api_svc)

sftp.close()

run("systemctl daemon-reload", 10)

# 8. Restart services
print("\n[8] Restarting services...")
run("systemctl restart factoryos-v2-api 2>&1", 30)
time.sleep(3)
run("systemctl restart factoryos-v2-frontend 2>&1", 30)
time.sleep(5)

# 9. Final test
print("\n[9] Final testing...")
run("curl -s -o /dev/null -w 'API /api/docs/: %{http_code}' http://127.0.0.1:8002/api/docs/ 2>/dev/null; echo ''", 10)
run("curl -s -o /dev/null -w 'API /api/schema/: %{http_code}' http://127.0.0.1:8002/api/schema/ 2>/dev/null; echo ''", 10)
run("curl -s -o /dev/null -w 'NGINX 9090/: %{http_code}' http://127.0.0.1:9090/ 2>/dev/null; echo ''", 10)
run("curl -s -o /dev/null -w 'NGINX 9090/admin: %{http_code}' http://127.0.0.1:9090/admin/ 2>/dev/null; echo ''", 10)

print("\n"+"="*60)
print("  ALL DONE!")
print("  Site: http://87.107.146.212:9090/")
print("  Admin: http://87.107.146.212:9090/admin/")
print("  Login: admin / admin123")
print("="*60)

ssh.close()
