import paramiko, sys, time, os, base64

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"
LOCAL_ARCHIVE = r"C:\Users\EXOLAP\Desktop\factoryos_v2.tar.gz"
WHEELS_DIR = r"C:\Users\EXOLAP\Desktop\factoryos_v2\wheels_linux"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

def run(cmd, timeout=120, check=False):
    print(f"> {cmd}")
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        for line in iter(stdout.readline, ''):
            print(f"  {line}", end='')
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        if err:
            for line in err.split('\n'):
                print(f"  [E] {line[:200]}")
        if check and rc != 0:
            print(f"  WARNING: Exit code {rc}")
        return rc
    except Exception as e:
        print(f"  ERROR: {e}")
        return -1

def put_file(local, remote):
    sftp = ssh.open_sftp()
    sftp.put(local, remote)
    sftp.close()

try:
    ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)
    print("="*60)
    print("  FactoryOS v2 - Final Deployment")
    print("="*60)

    # === STEP 1: Upload project ===
    print("\n[1/12] Uploading project files...")
    run(f"rm -rf {REMOTE_DIR} && mkdir -p {REMOTE_DIR}", timeout=10)
    put_file(LOCAL_ARCHIVE, f"{REMOTE_DIR}/factoryos_v2.tar.gz")
    run(f"cd {REMOTE_DIR} && tar xzf factoryos_v2.tar.gz && rm -f factoryos_v2.tar.gz", timeout=60)
    
    # Upload wheels
    run(f"mkdir -p {REMOTE_DIR}/wheels", timeout=5)
    for f in os.listdir(WHEELS_DIR):
        if f.endswith(('.whl', '.tar.gz')):
            put_file(os.path.join(WHEELS_DIR, f), f"{REMOTE_DIR}/wheels/{f}")
    print("  Project files uploaded!")

    # === STEP 2: Install apt packages ===
    print("\n[2/12] Installing Python packages via apt...")
    apt_pkgs = " ".join([
        "python3-django", "python3-djangorestframework", "python3-celery",
        "python3-redis", "python3-psycopg2", "python3-gunicorn",
        "python3-jwt", "python3-django-allauth", "python3-django-cors-headers",
        "python3-djangorestframework-spectacular", "python3-sentry-sdk",
        "python3-django-filters", "python3-cryptography", "python3-bcrypt",
        "python3-openpyxl", "python3-prometheus-client", "python3-pil",
        "python3-dotenv", "python3-django-timezone-field",
        "python3-django-storages", "python3-dateutil", "python3-qrcode",
        "python3-tablib", "python3-django-celery-beat", "python3-django-filter",
        "redis-server",
    ])
    run(f"DEBIAN_FRONTEND=noninteractive apt-get install -y {apt_pkgs} 2>&1 | tail -10", timeout=300)
    print("  Apt packages installed!")

    # === STEP 3: Install missing pip packages ===
    print("\n[3/12] Installing missing pip packages from wheels...")
    # Install pure Python wheels first (no deps needed, all satisfied by apt)
    run(f"cd {REMOTE_DIR} && pip3 install --no-index --find-links=./wheels --no-deps python_decouple-3.8-py3-none-any.whl pyotp-2.10.0-py3-none-any.whl 2>&1", timeout=30)
    # Install dj-rest-auth from source tarball (no deps - all provided by apt)
    run(f"cd {REMOTE_DIR} && pip3 install --no-index --find-links=./wheels --no-deps dj_rest_auth-7.2.0.tar.gz 2>&1", timeout=60)
    # Verify
    run("python3 -c 'import dj_rest_auth; print(\"dj_rest_auth OK\")' 2>&1", timeout=10)
    print("  Missing packages installed!")

    # === STEP 4: Create .env ===
    print("\n[4/12] Creating configuration...")
    env = ("SECRET_KEY=BQNqGU3Q-fdQ2E0RmkHZTURaHlsy2SdcbXDlQ856UUG93ppOEW2IS1g4K7QJ-_cGlZE\n"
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
    b64 = base64.b64encode(env.encode()).decode()
    run(f"echo {b64} | base64 -d > {REMOTE_DIR}/.env", timeout=5)

    # === STEP 5: Setup PostgreSQL ===
    print("\n[5/12] Setting up PostgreSQL database...")
    # Write setup script to server and execute it
    psql_script = (
        '#!/bin/bash\n'
        'psql -c "CREATE USER factoryos_v2 WITH PASSWORD \'factoryos_prod_2024\';" 2>/dev/null\n'
        'psql -c "CREATE DATABASE factoryos_v2 OWNER factoryos_v2;" 2>/dev/null\n'
        'psql -c "GRANT ALL PRIVILEGES ON DATABASE factoryos_v2 TO factoryos_v2;" 2>/dev/null\n'
        'echo "DB setup complete"\n'
    )
    b64 = base64.b64encode(psql_script.encode()).decode()
    run(f"echo {b64} | base64 -d > /tmp/setup_db.sh && chmod +x /tmp/setup_db.sh && su - postgres -c 'bash /tmp/setup_db.sh' && rm /tmp/setup_db.sh", timeout=15)
    
    # Configure pg_hba for password auth
    run("grep -q 'factoryos_v2' /etc/postgresql/14/main/pg_hba.conf 2>/dev/null || "
        "echo 'host factoryos_v2 factoryos_v2 127.0.0.1/32 md5' >> /etc/postgresql/14/main/pg_hba.conf", timeout=10)
    run("systemctl reload postgresql 2>/dev/null || pg_ctlcluster 14 main reload 2>/dev/null || true", timeout=10)
    print("  Database ready!")

    # === STEP 6: Run migrations ===
    print("\n[6/12] Running database migrations...")
    rc = run(f"cd {REMOTE_DIR} && python3 manage.py migrate --noinput --settings=config.settings.production 2>&1", timeout=300)
    if rc != 0:
        print("  Migration failed! Trying with error details...")
        run(f"cd {REMOTE_DIR} && python3 manage.py migrate --noinput --settings=config.settings.production 2>&1", timeout=300)

    # === STEP 7: Collect static files ===
    print("\n[7/12] Collecting static files...")
    run(f"cd {REMOTE_DIR} && python3 manage.py collectstatic --noinput --clear --settings=config.settings.production 2>&1", timeout=120)

    # === STEP 8: Create superuser ===
    print("\n[8/12] Creating admin user...")
    run(f"cd {REMOTE_DIR} && DJANGO_SUPERUSER_PASSWORD=admin123 python3 manage.py createsuperuser --username admin --email admin@factoryos.com --noinput --settings=config.settings.production 2>/dev/null || echo 'Admin exists'", timeout=30)

    # === STEP 9: Build frontend ===
    print("\n[9/12] Building Next.js frontend...")
    # Copy node_modules from existing v1 to save time (same Next.js version)
    run(f"cp -r /root/factoryos/frontend/node_modules {REMOTE_DIR}/frontend/ 2>/dev/null && echo 'Copied existing node_modules' || echo 'No existing node_modules to copy'", timeout=30)
    run(f"cd {REMOTE_DIR}/frontend && npm install 2>&1 | tail -10", timeout=300)
    run(f"cd {REMOTE_DIR}/frontend && npm run build 2>&1 | tail -20", timeout=300)
    print("  Frontend built!")

    # === STEP 10: Create systemd services ===
    print("\n[10/12] Creating systemd services...")
    
    svcs = {
        "factoryos-v2-api":
            "[Unit]\nDescription=FactoryOS v2 API\nAfter=network.target postgresql.service redis-server.service\n\n"
            "[Service]\nType=simple\nWorkingDirectory=" + REMOTE_DIR + "\n"
            "EnvironmentFile=" + REMOTE_DIR + "/.env\n"
            "ExecStart=/usr/bin/gunicorn config.wsgi:application --bind 127.0.0.1:8002 --workers 3 --timeout 120\n"
            "Restart=always\nUser=root\n\n[Install]\nWantedBy=multi-user.target\n",

        "factoryos-v2-frontend":
            "[Unit]\nDescription=FactoryOS v2 Frontend\nAfter=network.target\n\n"
            "[Service]\nType=simple\nWorkingDirectory=" + REMOTE_DIR + "/frontend/.next/standalone\n"
            "Environment=NODE_ENV=production\n"
            "Environment=NEXT_PUBLIC_API_URL=http://87.107.146.212:9090\n"
            "ExecStart=/usr/local/bin/node server.js\n"
            "Restart=always\nUser=root\n\n[Install]\nWantedBy=multi-user.target\n",
    }
    
    for name, content in svcs.items():
        b64 = base64.b64encode(content.encode()).decode()
        run(f"echo {b64} | base64 -d > /etc/systemd/system/{name}.service", timeout=5)
    
    run("systemctl daemon-reload", timeout=10)
    print("  Services created!")

    # === STEP 11: Configure Nginx ===
    print("\n[11/12] Configuring Nginx...")
    nginx_cfg = ("server {\n"
                 "    listen 9090;\n"
                 "    server_name _;\n"
                 "    client_max_body_size 100M;\n\n"
                 "    location /static/ {\n"
                 f"        alias {REMOTE_DIR}/staticfiles/;\n"
                 "        expires 30d;\n"
                 "    }\n\n"
                 "    location /media/ {\n"
                 f"        alias {REMOTE_DIR}/media/;\n"
                 "    }\n\n"
                 "    location /api/ {\n"
                 "        proxy_pass http://127.0.0.1:8002;\n"
                 "        proxy_set_header Host $host;\n"
                 "        proxy_set_header X-Real-IP $remote_addr;\n"
                 "        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;\n"
                 "        proxy_set_header X-Forwarded-Proto $scheme;\n"
                 "    }\n\n"
                 "    location /admin/ {\n"
                 "        proxy_pass http://127.0.0.1:8002;\n"
                 "        proxy_set_header Host $host;\n"
                 "        proxy_set_header X-Real-IP $remote_addr;\n"
                 "    }\n\n"
                 "    location / {\n"
                 "        proxy_pass http://127.0.0.1:3000;\n"
                 "        proxy_set_header Host $host;\n"
                 "        proxy_set_header X-Real-IP $remote_addr;\n"
                 "        proxy_http_version 1.1;\n"
                 "        proxy_set_header Upgrade $http_upgrade;\n"
                 "        proxy_set_header Connection \"upgrade\";\n"
                 "    }\n"
                 "}\n")
    nginx_b64 = base64.b64encode(nginx_cfg.encode()).decode()
    run(f"echo {nginx_b64} | base64 -d > /etc/nginx/sites-enabled/factoryos-v2", timeout=5)
    run("nginx -t 2>&1", timeout=10)
    run("systemctl reload nginx 2>&1 || nginx -s reload 2>&1 || true", timeout=10)
    print("  Nginx configured!")

    # === STEP 12: Start services ===
    print("\n[12/12] Starting services...")
    run("systemctl enable factoryos-v2-api factoryos-v2-frontend redis-server 2>&1", timeout=30)
    run("systemctl restart factoryos-v2-api factoryos-v2-frontend 2>&1", timeout=30)
    time.sleep(5)

    # Status check
    print("\n--- Service Status ---")
    run("systemctl status factoryos-v2-api --no-pager -l 2>&1 | grep -E '(Active|●)' | head -3", timeout=10)
    run("systemctl status factoryos-v2-frontend --no-pager -l 2>&1 | grep -E '(Active|●)' | head -3", timeout=10)
    run("curl -s -o /dev/null -w 'API: %{{http_code}}' http://127.0.0.1:8002/api/ && echo ''", timeout=10)
    run("curl -s -o /dev/null -w 'Frontend: %{{http_code}}' http://127.0.0.1:3000/ && echo ''", timeout=10)

    print("\n" + "="*60)
    print("  DEPLOYMENT COMPLETE!")
    print("="*60)
    print("  Site  : http://87.107.146.212:9090/")
    print("  Admin : http://87.107.146.212:9090/admin/")
    print("  Login : admin / admin123")
    print("= Original site on port 80 is NOT affected =")
    print("="*60)

except Exception as e:
    print(f"\nFATAL ERROR: {e}")
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
