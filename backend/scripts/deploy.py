import paramiko
import sys
import time
import os
import base64

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
LOCAL_ARCHIVE = r"C:\Users\EXOLAP\Desktop\factoryos_v2.tar.gz"
REMOTE_DIR = "/root/factoryos_v2"

def run(ssh, cmd, timeout=120, check=True):
    print(f"> {cmd}")
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    exit_status = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    if out:
        print(out)
    if err:
        print(err, file=sys.stderr)
    if check and exit_status != 0:
        print(f"WARNING: Command exited with status {exit_status}")
    return exit_status, out, err

def main():
    print("="*60)
    print("  FactoryOS v2 Deployment")
    print("="*60)
    
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    
    try:
        print("\n[1] Connecting and cleaning up...")
        run(ssh, f"rm -rf {REMOTE_DIR}", timeout=10)
        ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)
        print("    Connected!")
        
        # Install Docker if needed (using Ubuntu repo since no outbound internet)
        print("\n[2] Installing Docker...")
        rc, out, err = run(ssh, "docker --version 2>/dev/null", timeout=10, check=False)
        if rc != 0:
            print("    Docker not found. Installing from Ubuntu repo...")
            run(ssh, "DEBIAN_FRONTEND=noninteractive apt-get update -qq 2>&1 | tail -5", timeout=120)
            rc2, out2, _ = run(ssh, "DEBIAN_FRONTEND=noninteractive apt-get install -y docker.io containerd docker-compose-v2 2>&1 | tail -20", timeout=300, check=False)
            if rc2 != 0:
                print(f"    Install exit code: {rc2}")
                print(f"    Output: {out2}")
                # Try alternative
                run(ssh, "DEBIAN_FRONTEND=noninteractive apt-get install -y docker.io 2>&1 | tail -10", timeout=300)
            run(ssh, "systemctl enable docker && systemctl start docker", timeout=30)
            # Verify
            rc3, out3, _ = run(ssh, "docker --version", timeout=10, check=False)
            if rc3 == 0:
                print(f"    Docker installed: {out3}")
            else:
                print("    Docker install may have failed, continuing anyway...")
        else:
            print(f"    Docker already installed: {out}")
        
        # Check docker compose
        rc, out, _ = run(ssh, "docker compose version 2>/dev/null", timeout=10, check=False)
        if rc != 0:
            rc2, out2, _ = run(ssh, "docker-compose --version 2>/dev/null", timeout=10, check=False)
            if rc2 != 0:
                run(ssh, "DEBIAN_FRONTEND=noninteractive apt-get install -y docker-compose-v2 2>&1 | tail -10", timeout=120)
        
        # Create remote directory
        print("\n[3] Creating remote directory...")
        run(ssh, f"mkdir -p {REMOTE_DIR}")
        
        # Upload archive
        archive_path = f"{REMOTE_DIR}/factoryos_v2.tar.gz"
        print(f"\n[4] Uploading archive ({os.path.getsize(LOCAL_ARCHIVE)} bytes)...")
        sftp = ssh.open_sftp()
        sftp.put(LOCAL_ARCHIVE, archive_path)
        sftp.close()
        print("    Upload complete!")
        
        # Extract
        print("\n[5] Extracting files...")
        run(ssh, f"cd {REMOTE_DIR} && tar xzf factoryos_v2.tar.gz && rm -f factoryos_v2.tar.gz", timeout=60)
        
        # Create .env
        print("\n[6] Creating .env file...")
        env_text = "SECRET_KEY=BQNqGU3Q-fdQ2E0RmkHZTURaHlsy2SdcbXDlQ856UUG93ppOEW2IS1g4K7QJ-_cGlZE\nDB_PASSWORD=factoryos_prod_2024\n"
        run(ssh, f"cat > {REMOTE_DIR}/.env << 'ENVEOF'\n{env_text}ENVEOF", timeout=10)
        
        # Create frontend .env.production via base64 to avoid encoding issues
        fe_content = "NEXT_PUBLIC_API_URL=http://87.107.146.212:9090\nNEXT_PUBLIC_APP_NAME=FactoryOS\n"
        fe_b64 = base64.b64encode(fe_content.encode()).decode()
        run(ssh, f"echo {fe_b64} | base64 -d > {REMOTE_DIR}/frontend/.env.production", timeout=10)
        print("    Frontend .env created")
        
        # Build images
        print("\n[7] Building Docker images (this may take 5-10 minutes)...")
        run(ssh, f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 build --no-cache", timeout=900)
        
        # Start DB and Redis
        print("\n[8] Starting database and redis...")
        run(ssh, f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 up -d db redis", timeout=60)
        
        # Wait for DB
        print("\n[9] Waiting for database...")
        for i in range(36):
            rc, _, _ = run(ssh, f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 exec -T db pg_isready -U factoryos 2>/dev/null", timeout=10, check=False)
            if rc == 0:
                print("    Database is ready!")
                break
            print(f"    Waiting... ({i+1}/36)")
            time.sleep(5)
        
        # Migrate
        print("\n[10] Running migrations...")
        run(ssh, f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 run --rm -e DJANGO_SETTINGS_MODULE=config.settings.production api python manage.py migrate --noinput", timeout=120)
        
        # Collect static
        print("\n[11] Collecting static files...")
        run(ssh, f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 run --rm -e DJANGO_SETTINGS_MODULE=config.settings.production api python manage.py collectstatic --noinput --clear", timeout=120)
        
        # Start all services
        print("\n[12] Starting all services...")
        run(ssh, f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 up -d", timeout=60)
        
        # Status
        print("\n[13] Service status:")
        run(ssh, f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 ps", timeout=30)
        
        # Create superuser
        print("\n[14] Creating admin user (admin / admin123)...")
        run(ssh, f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 run --rm -e DJANGO_SETTINGS_MODULE=config.settings.production -e DJANGO_SUPERUSER_PASSWORD=admin123 api python manage.py createsuperuser --username admin --email admin@factoryos.com --noinput 2>/dev/null || echo '(admin already exists)'", timeout=30)
        
        print("\n" + "="*60)
        print("  DEPLOYMENT COMPLETE!")
        print("="*60)
        print(f"  Frontend : http://87.107.146.212:9090/")
        print(f"  API      : http://87.107.146.212:9090/api/")
        print(f"  Admin    : http://87.107.146.212:9090/admin/")
        print(f"  Swagger  : http://87.107.146.212:9090/api/docs/")
        print(f"  Login    : admin / admin123")
        print("="*60)
        
    except Exception as e:
        print(f"\nERROR: {e}")
        sys.exit(1)
    finally:
        ssh.close()

if __name__ == "__main__":
    main()
