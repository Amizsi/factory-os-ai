import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=20)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    print(f"\n$ {cmd}")
    if out: print(out[:2000])
    if err: print(f"ERR: {err[:500]}")
    return rc, out

# Docker images cache
run("docker images 2>/dev/null || echo 'Docker not available'")

# Check if node/npm is installed
run("node --version 2>/dev/null; npm --version 2>/dev/null; which node npm 2>/dev/null")

# Check python packages
run("pip3 list 2>/dev/null | grep -iE 'django|gunicorn|celery|redis|psycopg' | head -20")

# Check if there's a local pip cache or mirror
run("pip3 cache list 2>/dev/null | head -5")
run("ls /root/.cache/pip/ 2>/dev/null | head -5")

# Check existing services we might reuse
run("systemctl list-units --type=service --state=running 2>/dev/null | grep -iE 'postgres|redis|nginx|docker' | head -10")

# Check for podman or other container tools
run("which podman 2>/dev/null; podman --version 2>/dev/null")

# Check nginx config files for existing frontend
run("ls /etc/nginx/sites-enabled/ /etc/nginx/conf.d/ 2>/dev/null")
run("cat /etc/nginx/nginx.conf 2>/dev/null | head -30")

# Check existing factoryos frontend
run("ls /root/factoryos/frontend/ 2>/dev/null | head -10")
run("cat /root/factoryos/frontend/package.json 2>/dev/null | head -20")

ssh.close()
