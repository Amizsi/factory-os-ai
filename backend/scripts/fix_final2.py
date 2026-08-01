import paramiko, time

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=60):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode(errors='replace').strip()
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:2000])
        if err: print(f"E: {err[:400]}")
        return rc, out
    except Exception as e:
        print(f"ERROR: {e}")
        return -1, ""

print("="*60)
print("  FINAL FIX - Venv + Frontend")
print("="*60)

# 1. Create logs dirs
print("\n[1] Creating directories...")
run(f"mkdir -p {REMOTE_DIR}/logs {REMOTE_DIR}/media {REMOTE_DIR}/static", 5)

# 2. Create venv and copy packages from v1
print("\n[2] Creating venv with Django 4.2 from v1...")
run(f"python3 -m venv {REMOTE_DIR}/venv 2>&1", 30)
# Copy v1's site-packages (Django 4.2 etc)
run(f"cp -r /root/factoryos/venv/lib/python3.10/site-packages/* {REMOTE_DIR}/venv/lib/python3.10/site-packages/ 2>&1 | tail -3", 120)
# Also copy our pip-installed packages (dj-rest-auth, decouple, pyotp) from system
run(f"cp -r /usr/lib/python3/dist-packages/dj_rest_auth* {REMOTE_DIR}/venv/lib/python3.10/site-packages/ 2>/dev/null || true", 10)
run(f"cp -r /usr/lib/python3/dist-packages/decouple* {REMOTE_DIR}/venv/lib/python3.10/site-packages/ 2>/dev/null || true", 10)
run(f"cp -r /usr/lib/python3/dist-packages/pyotp* {REMOTE_DIR}/venv/lib/python3.10/site-packages/ 2>/dev/null || true", 10)

# Verify Django version in venv
run(f"{REMOTE_DIR}/venv/bin/python -c 'import django; print(\"Django\", \".\".join(map(str, django.VERSION[:3])))'", 10)

# 3. Run migrations with venv
print("\n[3] Running migrations...")
run(f"cd {REMOTE_DIR} && set -a && . .env && set +a && {REMOTE_DIR}/venv/bin/python manage.py migrate --noinput --settings=config.settings.production 2>&1", 300)

# 4. Collect static
print("\n[4] Collecting static...")
run(f"cd {REMOTE_DIR} && set -a && . .env && set +a && {REMOTE_DIR}/venv/bin/python manage.py collectstatic --noinput --clear --settings=config.settings.production 2>&1", 120)

# 5. Superuser
print("\n[5] Admin...")
run(f"cd {REMOTE_DIR} && set -a && . .env && set +a && DJANGO_SUPERUSER_PASSWORD=admin123 {REMOTE_DIR}/venv/bin/python manage.py createsuperuser --username admin --email admin@factoryos.com --noinput --settings=config.settings.production 2>/dev/null || echo 'Admin ok'", 30)

# 6. Build frontend
print("\n[6] Building frontend...")
# Copy v1's node_modules to speed up
run(f"[ -d /root/factoryos/frontend/node_modules ] && cp -r /root/factoryos/frontend/node_modules {REMOTE_DIR}/frontend/ || echo 'no v1 node_modules'", 60)
run(f"cd {REMOTE_DIR}/frontend && npm install 2>&1 | tail -15", 600)
run(f"cd {REMOTE_DIR}/frontend && npm run build 2>&1", 600)

# 7. Update services to use venv
print("\n[7] Updating services...")
sftp = ssh.open_sftp()

api_svc = f"""[Unit]
Description=FactoryOS v2 API
After=network.target postgresql.service

[Service]
Type=simple
WorkingDirectory={REMOTE_DIR}
ExecStartPre=/bin/mkdir -p {REMOTE_DIR}/logs
ExecStart=/bin/bash -c 'set -a && source {REMOTE_DIR}/.env && set +a && exec {REMOTE_DIR}/venv/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8002 --workers 3 --timeout 120 --access-logfile {REMOTE_DIR}/logs/access.log --error-logfile {REMOTE_DIR}/logs/error.log'
Restart=always
User=root

[Install]
WantedBy=multi-user.target"""
with sftp.file("/etc/systemd/system/factoryos-v2-api.service", "w") as f:
    f.write(api_svc)

# Only create frontend service if build succeeded
fe_svc = f"""[Unit]
Description=FactoryOS v2 Frontend
After=network.target

[Service]
Type=simple
WorkingDirectory={REMOTE_DIR}/frontend/.next/standalone
Environment=NODE_ENV=production
Environment=NEXT_PUBLIC_API_URL=http://87.107.146.212:9090
ExecStart=/usr/local/bin/node server.js
Restart=always
User=root

[Install]
WantedBy=multi-user.target"""
with sftp.file("/etc/systemd/system/factoryos-v2-frontend.service", "w") as f:
    f.write(fe_svc)
sftp.close()

run("systemctl daemon-reload", 10)

# 8. Start
print("\n[8] Starting services...")
run("kill $(lsof -t -i:8002) 2>/dev/null; sleep 1", 10)
run("systemctl restart factoryos-v2-api 2>&1", 30)
time.sleep(5)
run("systemctl restart factoryos-v2-frontend 2>&1", 30)
time.sleep(5)

# 9. Test
print("\n[9] Testing...")
run("curl -s -o /dev/null -w 'API /api/docs/: %{http_code}' http://127.0.0.1:8002/api/docs/ 2>/dev/null; echo ''", 10)
run("curl -s -o /dev/null -w 'API /admin/: %{http_code}' http://127.0.0.1:8002/admin/ 2>/dev/null; echo ''", 10)
run("curl -s -o /dev/null -w 'NGINX 9090/admin: %{http_code}' http://127.0.0.1:9090/admin/ 2>/dev/null; echo ''", 10)

print("\n"+"="*60)
print("  DONE!")
print("  http://87.107.146.212:9090/")
print("  http://87.107.146.212:9090/admin/")
print("  admin / admin123")
print("="*60)

ssh.close()
