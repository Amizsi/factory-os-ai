import paramiko, sys, time, os, base64

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"
LOCAL_ARCHIVE = r"C:\Users\EXOLAP\Desktop\factoryos_v2.tar.gz"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

def run(cmd, timeout=120, check=True):
    print(f"> {cmd}")
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        for line in iter(stdout.readline, ''):
            print(f"  {line}", end='')
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        if err:
            print(f"  [stderr] {err[:500]}")
        if check and rc != 0:
            print(f"  WARNING: Exit code {rc}")
        return rc
    except Exception as e:
        print(f"  ERROR: {e}")
        return -1

def run_capture(cmd, timeout=30):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        out = stdout.read().decode(errors='replace').strip()
        rc = stdout.channel.recv_exit_status()
        return rc, out
    except:
        return -1, ""

try:
    ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)
    print("="*60)
    print("  FactoryOS v2 - Non-Docker Deployment")
    print("  Target: http://87.107.146.212:9090")
    print("="*60)

    # Step 1: Clean up and upload
    print("\n[1] Uploading project files...")
    run(f"rm -rf {REMOTE_DIR} && mkdir -p {REMOTE_DIR}", timeout=10)
    sftp = ssh.open_sftp()
    sftp.put(LOCAL_ARCHIVE, f"{REMOTE_DIR}/factoryos_v2.tar.gz")
    sftp.close()
    run(f"cd {REMOTE_DIR} && tar xzf factoryos_v2.tar.gz && rm -f factoryos_v2.tar.gz", timeout=60)
    print("  Files uploaded!")

    # Step 2: Install system packages (Python deps)
    print("\n[2] Installing Python dependencies via apt...")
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
    ])
    run(f"DEBIAN_FRONTEND=noninteractive apt-get install -y {apt_pkgs} 2>&1 | tail -20", timeout=300)

    # Step 3: Install npm dependencies and build frontend
    print("\n[3] Building frontend...")
    run(f"cd {REMOTE_DIR}/frontend && npm install 2>&1 | tail -20", timeout=300)
    run(f"cd {REMOTE_DIR}/frontend && npm run build 2>&1 | tail -20", timeout=300)
    print("  Frontend built!")

    # Step 4: Create .env
    print("\n[4] Creating configuration files...")
    env_content = "SECRET_KEY=BQNqGU3Q-fdQ2E0RmkHZTURaHlsy2SdcbXDlQ856UUG93ppOEW2IS1g4K7QJ-_cGlZE\nDB_PASSWORD=factoryos_prod_2024\nDEBUG=False\n"
    env_content += "DB_NAME=factoryos_v2\nDB_USER=factoryos_v2\nDB_HOST=localhost\nDB_PORT=5432\n"
    env_content += "CORS_ALLOWED_ORIGINS=http://87.107.146.212:9090\nCSRF_TRUSTED_ORIGINS=http://87.107.146.212:9090\n"
    env_content += "ALLOWED_HOSTS=87.107.146.212,localhost,127.0.0.1\nREDIS_URL=redis://localhost:6379/1\n"
    env_content += "SECURE_SSL_REDIRECT=False\nSESSION_COOKIE_SECURE=False\nCSRF_COOKIE_SECURE=False\n"
    env_content += "SECURE_HSTS_SECONDS=0\nSECURE_HSTS_INCLUDE_SUBDOMAINS=False\nSECURE_HSTS_PRELOAD=False\n"
    env_b64 = base64.b64encode(env_content.encode()).decode()
    run(f"echo {env_b64} | base64 -d > {REMOTE_DIR}/.env", timeout=5)
    
    run(f"echo {base64.b64encode(b'NEXT_PUBLIC_API_URL=http://87.107.146.212:9090\nNEXT_PUBLIC_APP_NAME=FactoryOS\n').decode()} | base64 -d > {REMOTE_DIR}/frontend/.env.production", timeout=5)
    print("  Configuration created!")

    # Step 5: Create PostgreSQL database and user
    print("\n[5] Setting up PostgreSQL database...")
    rc, out = run_capture("su - postgres -c \"psql -tAc \\\"SELECT 1 FROM pg_roles WHERE rolname='factoryos_v2'\\\"\" 2>/dev/null", timeout=10)
    if out.strip() != "1":
        run("su - postgres -c \"psql -c \\\"CREATE USER factoryos_v2 WITH PASSWORD 'factoryos_prod_2024';\\\"\" 2>/dev/null || true", timeout=10)
        run("su - postgres -c \"psql -c \\\"CREATE DATABASE factoryos_v2 OWNER factoryos_v2;\\\"\" 2>/dev/null || true", timeout=10)
        run("su - postgres -c \"psql -c \\\"GRANT ALL PRIVILEGES ON DATABASE factoryos_v2 TO factoryos_v2;\\\"\" 2>/dev/null || true", timeout=10)
        print("  Database created!")
    else:
        print("  Database/user already exists")

    # Allow password auth for localhost
    run('bash -c \'echo "local   factoryos_v2   factoryos_v2   md5" >> /etc/postgresql/14/main/pg_hba.conf 2>/dev/null || true\'', timeout=5)
    run('bash -c \'echo "host    factoryos_v2   factoryos_v2   127.0.0.1/32   md5" >> /etc/postgresql/14/main/pg_hba.conf 2>/dev/null || true\'', timeout=5)
    run("systemctl reload postgresql 2>/dev/null || pg_ctlcluster 14 main reload 2>/dev/null || true", timeout=10)

    # Step 6: Run migrations
    print("\n[6] Running database migrations...")
    run(f"cd {REMOTE_DIR} && python3 manage.py migrate --noinput --settings=config.settings.production 2>&1", timeout=180)

    # Step 7: Collect static files
    print("\n[7] Collecting static files...")
    run(f"cd {REMOTE_DIR} && python3 manage.py collectstatic --noinput --clear --settings=config.settings.production 2>&1", timeout=120)

    # Step 8: Create superuser
    print("\n[8] Creating admin user...")
    run(f"cd {REMOTE_DIR} && DJANGO_SUPERUSER_PASSWORD=admin123 python3 manage.py createsuperuser --username admin --email admin@factoryos.com --noinput --settings=config.settings.production 2>/dev/null || echo 'Admin already exists'", timeout=30)

    # Step 9: Create systemd services
    print("\n[9] Creating systemd services...")
    
    # Gunicorn service
    gunicorn_service = """[Unit]
Description=FactoryOS v2 Gunicorn
After=network.target postgresql.service

[Service]
Type=simple
WorkingDirectory=/root/factoryos_v2
EnvironmentFile=/root/factoryos_v2/.env
ExecStart=/usr/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8002 --workers 3 --timeout 120
Restart=always
User=root

[Install]
WantedBy=multi-user.target
"""
    gunicorn_b64 = base64.b64encode(gunicorn_service.encode()).decode()
    run(f"echo {gunicorn_b64} | base64 -d > /etc/systemd/system/factoryos-v2-api.service", timeout=5)
    
    # Celery worker service
    celery_service = """[Unit]
Description=FactoryOS v2 Celery Worker
After=network.target redis-server.service

[Service]
Type=simple
WorkingDirectory=/root/factoryos_v2
EnvironmentFile=/root/factoryos_v2/.env
ExecStart=/usr/bin/celery -A config worker -l info
Restart=always
User=root

[Install]
WantedBy=multi-user.target
"""
    celery_b64 = base64.b64encode(celery_service.encode()).decode()
    run(f"echo {celery_b64} | base64 -d > /etc/systemd/system/factoryos-v2-worker.service", timeout=5)

    # Celery beat service
    beat_service = """[Unit]
Description=FactoryOS v2 Celery Beat
After=network.target redis-server.service

[Service]
Type=simple
WorkingDirectory=/root/factoryos_v2
EnvironmentFile=/root/factoryos_v2/.env
ExecStart=/usr/bin/celery -A config beat -l info --scheduler django_celery_beat.schedulers:DatabaseScheduler
Restart=always
User=root

[Install]
WantedBy=multi-user.target
"""
    beat_b64 = base64.b64encode(beat_service.encode()).decode()
    run(f"echo {beat_b64} | base64 -d > /etc/systemd/system/factoryos-v2-beat.service", timeout=5)

    # Next.js service
    nextjs_service = """[Unit]
Description=FactoryOS v2 Next.js Frontend
After=network.target

[Service]
Type=simple
WorkingDirectory=/root/factoryos_v2/frontend
Environment=NODE_ENV=production
Environment=NEXT_PUBLIC_API_URL=http://87.107.146.212:9090
ExecStart=/usr/local/bin/node server.js
Restart=always
User=root

[Install]
WantedBy=multi-user.target
"""
    nextjs_b64 = base64.b64encode(nextjs_service.encode()).decode()
    run(f"echo {nextjs_b64} | base64 -d > /etc/systemd/system/factoryos-v2-frontend.service", timeout=5)

    run("systemctl daemon-reload", timeout=10)

    # Step 10: Configure Nginx for port 9090
    print("\n[10] Configuring Nginx for port 9090...")
    nginx_conf = """server {
    listen 9090;
    server_name _;
    client_max_body_size 100M;

    location /static/ {
        alias /root/factoryos_v2/staticfiles/;
        expires 30d;
    }

    location /media/ {
        alias /root/factoryos_v2/media/;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8002;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /admin/ {
        proxy_pass http://127.0.0.1:8002;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
"""
    nginx_b64 = base64.b64encode(nginx_conf.encode()).decode()
    run(f"echo {nginx_b64} | base64 -d > /etc/nginx/sites-enabled/factoryos-v2", timeout=5)
    run("nginx -t 2>&1", timeout=10)
    run("systemctl reload nginx 2>&1 || nginx -s reload 2>&1 || true", timeout=10)
    print("  Nginx configured!")

    # Step 11: Start services
    print("\n[11] Starting services...")
    run("systemctl enable factoryos-v2-api factoryos-v2-worker factoryos-v2-beat factoryos-v2-frontend 2>&1", timeout=30)
    run("systemctl restart factoryos-v2-api factoryos-v2-worker factoryos-v2-beat factoryos-v2-frontend 2>&1", timeout=30)
    
    time.sleep(5)
    
    # Step 12: Check status
    print("\n[12] Service status:")
    run("systemctl status factoryos-v2-api --no-pager -l 2>&1 | head -15", timeout=10)
    run("systemctl status factoryos-v2-frontend --no-pager -l 2>&1 | head -15", timeout=10)

    print("\n" + "="*60)
    print("  DEPLOYMENT COMPLETE!")
    print("="*60)
    print("  Frontend : http://87.107.146.212:9090/")
    print("  API      : http://87.107.146.212:9090/api/")
    print("  Admin    : http://87.107.146.212:9090/admin/")
    print("  Login    : admin / admin123")
    print("  NOTE: Original site on port 80 is NOT affected.")
    print("="*60)

except Exception as e:
    print(f"\nERROR: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
finally:
    ssh.close()
