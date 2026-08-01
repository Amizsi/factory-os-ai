import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=15):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        rc = stdout.channel.recv_exit_status()
        out = stdout.read().decode(errors='replace').strip()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:2000])
        if err: print(f"ERR: {err[:300]}")
    except Exception as e:
        print(f"  ERROR")

# Check apt python packages
pkgs = [
    "python3-django", "python3-djangorestframework", "python3-celery",
    "python3-redis", "python3-psycopg2", "python3-gunicorn",
    "python3-cors-headers", "python3-jwt", "python3-allauth",
    "python3-drf-spectacular", "python3-sentry-sdk",
    "python3-django-filter", "python3-cryptography", "python3-bcrypt",
    "python3-openpyxl", "python3-prometheus-client",
    "python3-pil", "python3-dotenv",
]
for pkg in pkgs:
    stdin, stdout, stderr = ssh.exec_command(f"apt-cache show {pkg} 2>/dev/null | grep -E '^(Package|Version|Description-md5)' | head -3 || echo 'NOT_FOUND'", timeout=10)
    out = stdout.read().decode(errors='replace').strip()
    if 'NOT_FOUND' not in out and 'not found' not in out.lower() and out:
        ver = ""
        stdin2, stdout2, _ = ssh.exec_command(f"apt-cache policy {pkg} 2>/dev/null | grep 'Candidate'", timeout=5)
        ver = stdout2.read().decode(errors='replace').strip()
        if 'NOT_FOUND' not in out:
            found = out.split('\n')[0] if '\n' in out else out
            print(f"  {pkg}: AVAILABLE ({found[:100]})")
    else:
        print(f"  {pkg}: NOT FOUND via apt")

# Check npm access
print("\n--- NPM registry access ---")
run("npm config get registry 2>/dev/null", 5)
run("timeout 10 npm view next version 2>&1 | head -3 || echo 'npm fail'", 15)

# Check pip access
print("\n--- PIP access ---")
run("pip3 config list 2>/dev/null || echo 'no pip config'", 5)
run("timeout 10 pip3 install django 2>&1 | head -5 || echo 'pip fail'", 15)

# Check proxy in various places
print("\n--- Proxy/docker mirror ---")
run("cat /etc/systemd/system/docker.service.d/*.conf 2>/dev/null || echo 'no docker override'", 5)
run("systemctl cat docker 2>/dev/null | grep -i proxy | head -5", 5)

ssh.close()
