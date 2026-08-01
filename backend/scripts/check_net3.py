import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=20)

def run(cmd, timeout=10):
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        rc = stdout.channel.recv_exit_status()
        out = stdout.read().decode(errors='replace').strip()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:1500])
        if err: print(f"ERR: {err[:300]}")
    except Exception as e:
        print(f"  TIMEOUT/ERROR")

# DNS and basic connectivity
run("cat /etc/resolv.conf", 5)
run("cat /etc/hosts | head -10", 5)

# Try different outbound ports
run("timeout 3 curl -sI --connect-timeout 3 http://google.com 2>&1 | head -3 || echo 'fail'", 10)
run("timeout 3 curl -sI --connect-timeout 3 https://google.com 2>&1 | head -3 || echo 'fail'", 10)

# Try registry on port 80
run("timeout 3 curl -sI --connect-timeout 3 http://registry-1.docker.io/v2/ 2>&1 | head -3 || echo 'fail'", 10)

# Check apt sources - maybe using Iranian mirrors
run("cat /etc/apt/sources.list", 5)
run("ls /etc/apt/sources.list.d/", 5)
for f in ['/etc/apt/sources.list', '/etc/apt/sources.list.d/ubuntu.sources']:
    run(f"cat {f} 2>/dev/null || echo 'no {f}'", 5)

# Check if pip can install (test)
run("timeout 10 pip3 install --dry-upgrade django 2>&1 | head -5 || echo 'pip fail'", 15)

# Check iptables
run("iptables -L -n --line-numbers 2>/dev/null | head -20 || echo 'no iptables'", 5)

# Check if docker daemon has mirror config
run("docker info 2>/dev/null | grep -i -A5 mirror", 10)

# Check old v1 setup - how did they install deps?
run("ls /root/factoryos/venv/pyvenv.cfg 2>/dev/null && head -10 /root/factoryos/venv/pyvenv.cfg", 5)
run("ls /root/factoryos/requirements*.txt 2>/dev/null", 5)
run("pip3 list --format=columns 2>/dev/null | head -30", 10)

ssh.close()
