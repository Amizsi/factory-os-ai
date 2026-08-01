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
        if out: print(out[:1000])
        if err: print(f"ERR: {err[:300]}")
    except Exception as e:
        print(f"  TIMEOUT/ERROR: {e}")

# Check for dj-rest-auth and other missing pkgs
for pkg in ["python3-dj-rest-auth", "python3-django-rest-auth", "dj-rest-auth", "rest-auth"]:
    run(f"apt-cache search {pkg} 2>/dev/null | head -5", 10)

# Check redis
run("which redis-server 2>/dev/null || echo 'no redis-server'", 5)
run("apt-cache policy redis-server 2>/dev/null | head -3", 10)
run("systemctl status redis-server 2>/dev/null | head -5 || echo 'redis service not found'", 5)

# Check if the existing factoryos frontend has node_modules we can use
run("ls /root/factoryos/frontend/node_modules/next/package.json 2>/dev/null && head -5 /root/factoryos/frontend/node_modules/next/package.json | grep version", 5)

# Check if there's an existing virtualenv with more packages
run("ls /root/factoryos/venv/lib/python3.10/site-packages/ 2>/dev/null | grep -iE 'rest|allauth|cors|django' | head -20", 10)

ssh.close()
