import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=15):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

# Check what the new gunicorn on 8002 is running
print("=== New gunicorn process ===")
rc, out, err = run("cat /proc/416878/cmdline 2>/dev/null | tr '\\0' ' ' || echo 'Process gone'")
print(out[:300])

# Check its working directory
print("\n=== Working directory ===")
rc, out, err = run("ls -la /proc/416878/cwd 2>/dev/null || echo 'Process gone'")
print(out[:200])

# Check which python it's using
print("\n=== Python path ===")
rc, out, err = run("readlink -f /proc/416878/exe 2>/dev/null || echo 'Process gone'")
print(out[:200])

# Install celery (try apt first, then pip from mirror)
print("\n=== Installing celery ===")
rc, out, err = run("apt list --installed 2>/dev/null | grep -i celery", 10)
print(f"  apt packages: {out[:200] if out else '(none found)'}")

# Try pip install celery from jamahang mirror
print("\n=== Trying pip install celery ===")
rc, out, err = run("cd /root/factoryos_v2 && /root/factoryos_v2/venv/bin/pip install celery --index-url https://pypi.jamahang.ir/simple/ 2>&1 | tail -20", 120)
print(out[:1000])

# Check if celery is now installed
print("\n=== Verify celery ===")
rc, out, err = run("/root/factoryos_v2/venv/bin/python3 -c 'import celery; print(celery.__version__)' 2>&1")
print(out[:100])

# Now try migrations
print("\n=== Try migrations again ===")
rc, out, err = run("cd /root/factoryos_v2 && set -a && source .env && set +a && /root/factoryos_v2/venv/bin/python3 manage.py migrate --noinput 2>&1 | tail -30", 120)
print(f"  rc={rc}")
print(out[:1000])

ssh.close()
