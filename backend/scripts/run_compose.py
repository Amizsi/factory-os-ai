import paramiko, sys, time

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=120):
    print(f"\n$ {cmd}")
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    # Read output line by line
    for line in iter(stdout.readline, ''):
        print(f"  {line}", end='')
    rc = stdout.channel.recv_exit_status()
    err = stderr.read().decode(errors='replace').strip()
    if err:
        print(f"  [stderr] {err[:500]}")
    return rc

# First verify docker compose is available
rc = run("docker compose version 2>&1", timeout=10)
if rc != 0:
    rc2 = run("docker-compose --version 2>&1", timeout=10)
    if rc2 != 0:
        print("Docker Compose not available. Installing...")
        run("DEBIAN_FRONTEND=noninteractive apt-get install -y docker-compose-v2 2>&1", timeout=120)

# Build images
print("\n" + "="*60)
print("  Building Docker images...")
print("="*60)
run(f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 build api worker beat frontend 2>&1", timeout=900)

# Start db and redis
print("\n" + "="*60)
print("  Starting database and redis...")
print("="*60)
run(f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 up -d db redis 2>&1", timeout=60)

# Wait for db
print("\n" + "="*60)
print("  Waiting for database...")
print("="*60)
for i in range(36):
    stdin, s_out, s_err = ssh.exec_command(f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 exec -T db pg_isready -U factoryos 2>/dev/null", timeout=10)
    rc = s_out.channel.recv_exit_status()
    if rc == 0:
        print("  Database is ready!")
        break
    print(f"  Waiting... ({i+1}/36)")
    time.sleep(5)

# Migrate
print("\n" + "="*60)
print("  Running migrations...")
print("="*60)
run(f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 run --rm -e DJANGO_SETTINGS_MODULE=config.settings.production api python manage.py migrate --noinput 2>&1", timeout=180)

# Collectstatic
print("\n" + "="*60)
print("  Collecting static files...")
print("="*60)
run(f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 run --rm -e DJANGO_SETTINGS_MODULE=config.settings.production api python manage.py collectstatic --noinput --clear 2>&1", timeout=180)

# Start all services
print("\n" + "="*60)
print("  Starting all services...")
print("="*60)
run(f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 up -d 2>&1", timeout=120)

# Status
print("\n" + "="*60)
print("  Service Status:")
print("="*60)
run(f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 ps", timeout=30)

# Create superuser
print("\n" + "="*60)
print("  Creating admin user...")
print("="*60)
run(f"cd {REMOTE_DIR} && docker compose -p factoryos-v2 run --rm -e DJANGO_SETTINGS_MODULE=config.settings.production -e DJANGO_SUPERUSER_PASSWORD=admin123 api python manage.py createsuperuser --username admin --email admin@factoryos.com --noinput 2>/dev/null || echo 'Admin already exists'", timeout=30)

print("\n" + "="*60)
print("  DEPLOYMENT COMPLETE!")
print("="*60)
print("  http://87.107.146.212:9090/")
print("  Login: admin / admin123")
print("="*60)

ssh.close()
