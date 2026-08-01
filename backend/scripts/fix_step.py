import paramiko, sys, time, base64

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=30):
    print(f"> {cmd}")
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode(errors='replace').strip()
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(f"  {out[:1000]}")
        if err: print(f"  E: {err[:300]}")
        return rc, out
    except Exception as e:
        print(f"  ERROR: {e}")
        return -1, ""

print("="*60)
print("  STEP-BY-STEP FIX")
print("="*60)

# Step 1: Install Django 4.2 from pip (force upgrade)
print("\n[1] Installing Django 4.2 and deps from pip...")
run("pip3 install --upgrade --force-reinstall 'django>=4.2,<5.0' 'djangorestframework>=3.14,<3.16' 2>&1 | tail -10", 120)
run("python3 -c 'import django; print(\"Django\", \".\".join(map(str, django.VERSION[:3])))'", 10)

# Step 2: Kill old processes on 8002
print("\n[2] Freeing up port 8002...")
run("kill $(lsof -t -i:8002) 2>/dev/null; sleep 2; echo 'done'", 10)

# Step 3: Load env and run migrations
print("\n[3] Running migrations...")
run(f"cd {REMOTE_DIR} && set -a && . .env && set +a && python3 manage.py migrate --noinput --settings=config.settings.production 2>&1", 300)

# Step 4: Collect static
print("\n[4] Collecting static...")
run(f"cd {REMOTE_DIR} && set -a && . .env && set +a && python3 manage.py collectstatic --noinput --clear --settings=config.settings.production 2>&1", 120)

# Step 5: Create superuser
print("\n[5] Creating admin...")
run(f"cd {REMOTE_DIR} && set -a && . .env && set +a && DJANGO_SUPERUSER_PASSWORD=admin123 python3 manage.py createsuperuser --username admin --email admin@factoryos.com --noinput --settings=config.settings.production 2>/dev/null || echo 'Admin ok'", 30)

# Step 6: Fix frontend
print("\n[6] Building frontend...")
run(f"cd {REMOTE_DIR}/frontend && rm -rf node_modules .next && npm install 2>&1 | tail -10", 300)
run(f"cd {REMOTE_DIR}/frontend && npm run build 2>&1", 600)

# Step 7: Update service files
print("\n[7] Updating services...")
svc_api = f"""[Unit]
Description=FactoryOS v2 API
After=network.target postgresql.service

[Service]
Type=simple
WorkingDirectory={REMOTE_DIR}
ExecStart=/bin/bash -c 'set -a && source {REMOTE_DIR}/.env && set +a && exec /usr/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8002 --workers 3 --timeout 120'
Restart=always
User=root

[Install]
WantedBy=multi-user.target"""
sftp = ssh.open_sftp()
with sftp.file("/etc/systemd/system/factoryos-v2-api.service", "w") as f:
    f.write(svc_api)

svc_fe = f"""[Unit]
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
    f.write(svc_fe)
sftp.close()

run("systemctl daemon-reload", 10)

# Step 8: Restart
print("\n[8] Starting services...")
run("systemctl restart factoryos-v2-api 2>&1", 30)
time.sleep(3)
run("systemctl restart factoryos-v2-frontend 2>&1", 30)
time.sleep(5)

# Step 9: Test
print("\n[9] Testing...")
run("echo '--- Direct API ---'; curl -s -o /dev/null -w 'HTTP %{http_code}' http://127.0.0.1:8002/api/docs/ 2>/dev/null; echo ''", 10)
run("echo '--- Nginx 9090 ---'; curl -s -o /dev/null -w 'HTTP %{http_code}' http://127.0.0.1:9090/ 2>/dev/null; echo ''", 10)
run("echo '--- Nginx 9090/api ---'; curl -s -o /dev/null -w 'HTTP %{http_code}' http://127.0.0.1:9090/api/ 2>/dev/null; echo ''", 10)

print("\n"+"="*60)
print("  DONE! Check: http://87.107.146.212:9090/")
print("="*60)

ssh.close()
