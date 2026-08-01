import paramiko, sys, time, os, base64, subprocess

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"
LOCAL_ARCHIVE = r"C:\Users\EXOLAP\Desktop\factoryos_v2.tar.gz"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

def run(cmd, timeout=120, check=False):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        for line in iter(stdout.readline, ''):
            try:
                print(f"  {line}", end='')
            except:
                print(f"  [output]")
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        if err:
            for line in err.split('\n')[:5]:
                print(f"  [E] {line[:200]}")
        if check and rc != 0:
            print(f"  WARNING: Exit code {rc}")
        return rc
    except Exception as e:
        print(f"  ERROR: {e}")
        return -1

try:
    ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)
    print("="*60)
    print("  FactoryOS v2 - Final Deployment v2")
    print("="*60)

    # === STEP 1: Upload ===
    print("\n[1/11] Uploading project files...")
    run(f"rm -rf {REMOTE_DIR} && mkdir -p {REMOTE_DIR}", timeout=10)
    sftp = ssh.open_sftp()
    sftp.put(LOCAL_ARCHIVE, f"{REMOTE_DIR}/factoryos_v2.tar.gz")
    sftp.close()
    run(f"cd {REMOTE_DIR} && tar xzf factoryos_v2.tar.gz && rm -f factoryos_v2.tar.gz", timeout=60)
    print("  Uploaded!")

    # === STEP 2: Install apt packages (fixed list) ===
    print("\n[2/11] Installing Python packages via apt...")
    apt_pkgs = " ".join([
        "python3-django", "python3-djangorestframework", "python3-celery",
        "python3-redis", "python3-psycopg2", "python3-gunicorn",
        "python3-jwt", "python3-django-allauth", "python3-django-cors-headers",
        "python3-djangorestframework-spectacular", "python3-sentry-sdk",
        "python3-django-filters", "python3-cryptography", "python3-bcrypt",
        "python3-openpyxl", "python3-prometheus-client", "python3-pil",
        "python3-dotenv", "python3-django-timezone-field",
        "python3-django-storages", "python3-dateutil", "python3-qrcode",
        "python3-tablib", "python3-django-celery-beat",
        "python3-yaml", "redis-server",
    ])
    run(f"DEBIAN_FRONTEND=noninteractive apt-get install -y -qq {apt_pkgs} 2>&1 | tail -5", timeout=300)
    # Verify django installed
    run("python3 -c 'import django; print(\"Django\", django.VERSION)'", timeout=10)
    print("  Apt packages installed!")

    # === STEP 3: Install missing pip packages ===
    print("\n[3/11] Installing missing pip packages from wheels...")
    run(f"cd {REMOTE_DIR}/wheels && pip3 install --no-index --find-links=. --no-deps python_decouple-3.8-py3-none-any.whl pyotp-2.10.0-py3-none-any.whl 2>&1", timeout=30)
    run(f"cd {REMOTE_DIR}/wheels && pip3 install --no-index --find-links=. --no-deps dj_rest_auth-7.2.0.tar.gz 2>&1", timeout=60)
    run("python3 -c 'import dj_rest_auth; print(\"dj_rest_auth OK\")' 2>&1", timeout=10)
    run("python3 -c 'import decouple; import pyotp; print(\"decouple, pyotp OK\")' 2>&1", timeout=10)
    print("  Missing packages installed!")

    # === STEP 4: Create .env ===
    print("\n[4/11] Creating configuration...")
    env_text = ("SECRET_KEY=BQNqGU3Q-fdQ2E0RmkHZTURaHlsy2SdcbXDlQ856UUG93ppOEW2IS1g4K7QJ-_cGlZE\n"
                "DB_NAME=factoryos_v2\nDB_USER=factoryos_v2\nDB_PASSWORD=factoryos_prod_2024\n"
                "DB_HOST=localhost\nDB_PORT=5432\n"
                "CORS_ALLOWED_ORIGINS=http://87.107.146.212:9090\n"
                "CSRF_TRUSTED_ORIGINS=http://87.107.146.212:9090\n"
                "ALLOWED_HOSTS=87.107.146.212,localhost,127.0.0.1\n"
                "REDIS_URL=redis://localhost:6379/1\n"
                "SECURE_SSL_REDIRECT=False\nSESSION_COOKIE_SECURE=False\n"
                "CSRF_COOKIE_SECURE=False\nSECURE_HSTS_SECONDS=0\n"
                "SECURE_HSTS_INCLUDE_SUBDOMAINS=False\nSECURE_HSTS_PRELOAD=False\n"
                "DEBUG=False\n")
    run(f"echo '{base64.b64encode(env_text.encode()).decode()}' | base64 -d > {REMOTE_DIR}/.env", timeout=5)
    fe_env = "NEXT_PUBLIC_API_URL=http://87.107.146.212:9090\nNEXT_PUBLIC_APP_NAME=FactoryOS\n"
    run(f"echo '{base64.b64encode(fe_env.encode()).decode()}' | base64 -d > {REMOTE_DIR}/frontend/.env.production", timeout=5)
    print("  Config created!")

    # === STEP 5: Setup PostgreSQL ===
    print("\n[5/11] Setting up PostgreSQL database...")
    setup_psql = ("#!/bin/bash\nset -e\n"
                  "psql -c \"CREATE USER factoryos_v2 WITH PASSWORD 'factoryos_prod_2024';\" 2>/dev/null || true\n"
                  "psql -c \"CREATE DATABASE factoryos_v2 OWNER factoryos_v2;\" 2>/dev/null || true\n"
                  "psql -c \"GRANT ALL ON DATABASE factoryos_v2 TO factoryos_v2;\" 2>/dev/null || true\n"
                  "echo 'DB_OK'\n")
    b64 = base64.b64encode(setup_psql.encode()).decode()
    run(f"echo '{b64}' | base64 -d > /tmp/db_setup.sh && chmod +x /tmp/db_setup.sh && su - postgres -c '/tmp/db_setup.sh' && rm /tmp/db_setup.sh", timeout=15)
    run("grep -q 'factoryos_v2' /etc/postgresql/14/main/pg_hba.conf 2>/dev/null || "
        "echo 'host factoryos_v2 factoryos_v2 127.0.0.1/32 md5' >> /etc/postgresql/14/main/pg_hba.conf", timeout=5)
    run("systemctl reload postgresql 2>/dev/null || pg_ctlcluster 14 main reload 2>/dev/null || true", timeout=10)
    print("  Database ready!")

    # === STEP 6: Run migrations ===
    print("\n[6/11] Running database migrations...")
    rc = run(f"cd {REMOTE_DIR} && python3 manage.py migrate --noinput --settings=config.settings.production 2>&1", timeout=300, check=False)
    if rc != 0:
        print("\n  Migration failed. Retrying with full output...")
        run(f"cd {REMOTE_DIR} && python3 manage.py migrate --noinput --settings=config.settings.production 2>&1", timeout=300)

    # === STEP 7: Collect static files ===
    print("\n[7/11] Collecting static files...")
    run(f"cd {REMOTE_DIR} && python3 manage.py collectstatic --noinput --clear --settings=config.settings.production 2>&1", timeout=120)

    # === STEP 8: Create superuser ===
    print("\n[8/11] Creating admin user...")
    run(f"cd {REMOTE_DIR} && DJANGO_SUPERUSER_PASSWORD=admin123 python3 manage.py createsuperuser --username admin --email admin@factoryos.com --noinput --settings=config.settings.production 2>/dev/null || echo 'Admin exists'", timeout=30)

    # === STEP 9: Build frontend ===
    print("\n[9/11] Building Next.js frontend...")
    run(f"cp -r /root/factoryos/frontend/node_modules {REMOTE_DIR}/frontend/ 2>/dev/null; echo 'node_modules ready'", timeout=30)
    run(f"cd {REMOTE_DIR}/frontend && npm install 2>&1 | tail -5", timeout=300)
    run(f"cd {REMOTE_DIR}/frontend && npm run build 2>&1", timeout=600)
    print("  Frontend built!")

    # === STEP 10: Create services + Nginx ===
    print("\n[10/11] Creating services and Nginx config...")
    
    # API service
    svc_api = f"""[Unit]
Description=FactoryOS v2 API
After=network.target postgresql.service

[Service]
Type=simple
WorkingDirectory={REMOTE_DIR}
EnvironmentFile={REMOTE_DIR}/.env
ExecStart=/usr/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8002 --workers 3 --timeout 120
Restart=always
User=root

[Install]
WantedBy=multi-user.target"""
    sftp = ssh.open_sftp()
    with sftp.file("/etc/systemd/system/factoryos-v2-api.service", "w") as f:
        f.write(svc_api)
    
    # Frontend service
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

    # Nginx config
    nginx_cfg = f"""server {{
    listen 9090;
    server_name _;
    client_max_body_size 100M;

    location /static/ {{
        alias {REMOTE_DIR}/staticfiles/;
        expires 30d;
    }}

    location /media/ {{
        alias {REMOTE_DIR}/media/;
    }}

    location /api/ {{
        proxy_pass http://127.0.0.1:8002;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }}

    location /admin/ {{
        proxy_pass http://127.0.0.1:8002;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }}

    location / {{
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }}
}}"""
    nginx_b64 = base64.b64encode(nginx_cfg.encode()).decode()
    run(f"echo {nginx_b64} | base64 -d > /etc/nginx/sites-enabled/factoryos-v2", timeout=5)
    
    run("systemctl daemon-reload", timeout=10)
    run("nginx -t 2>&1", timeout=10)
    run("systemctl reload nginx 2>&1 || nginx -s reload 2>&1 || true", timeout=10)
    print("  Services and Nginx configured!")

    # === STEP 11: Start services ===
    print("\n[11/11] Starting services...")
    run("systemctl enable factoryos-v2-api factoryos-v2-frontend 2>&1", timeout=10)
    run("systemctl restart factoryos-v2-api 2>&1", timeout=30)
    time.sleep(3)
    run("systemctl restart factoryos-v2-frontend 2>&1", timeout=30)
    time.sleep(5)

    # Check
    run("echo '--- API Status ---'; curl -s -o /dev/null -w 'HTTP %{http_code}' http://127.0.0.1:8002/api/ 2>/dev/null || echo 'API not reachable'", timeout=10)
    run("echo '--- Frontend Status ---'; curl -s -o /dev/null -w 'HTTP %{http_code}' http://127.0.0.1:3000/ 2>/dev/null || echo 'Frontend not reachable'", timeout=10)

    print("\n" + "="*60)
    print("  DEPLOYMENT COMPLETE!")
    print("="*60)
    print("  Site  : http://87.107.146.212:9090/")
    print("  Admin : http://87.107.146.212:9090/admin/")
    print("  Login : admin / admin123")
    print("= Original site on port 80 is NOT affected =")
    print("="*60)

except Exception as e:
    print(f"\nFATAL: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
