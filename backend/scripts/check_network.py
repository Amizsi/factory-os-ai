import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=30)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    print(f"\n$ {cmd}")
    if out: print(out[:3000])
    if err: print(f"ERR: {err[:500]}")

# Network basics
run("ip route show default")
run("cat /etc/resolv.conf")
run("ping -c 2 -W 3 8.8.8.8 2>&1")
run("ping -c 2 -W 3 1.1.1.1 2>&1")

# DNS resolution
run("nslookup google.com 2>&1 || host google.com 2>&1 || echo 'no dig/host'")
run("nslookup registry-1.docker.io 2>&1 | head -10")

# Check if proxy is configured
run("env | grep -i proxy")
run("cat /etc/apt/apt.conf.d/*.conf 2>/dev/null | grep -i proxy | head -5")
run("cat /etc/environment 2>/dev/null | grep -i proxy")

# HTTP check with curl
run("curl -sI --connect-timeout 5 https://google.com 2>&1 | head -5")
run("curl -sI --connect-timeout 5 http://registry-1.docker.io/v2/ 2>&1 | head -5")

# Check if port 443 is blocked outbound
run("timeout 5 bash -c 'echo > /dev/tcp/8.8.8.8/443 && echo OK || echo FAIL' 2>&1")
run("timeout 5 bash -c 'echo > /dev/tcp/registry-1.docker.io/443 && echo OK || echo FAIL' 2>&1")

# Check if there's a local artifact mirror/repo
run("cat /etc/apt/sources.list 2>/dev/null")
run("ls /etc/apt/sources.list.d/ 2>/dev/null")

# Check ufw/firewall
run("ufw status 2>/dev/null || echo 'ufw not found'")
run("iptables -L -n 2>/dev/null | head -20")

# Check if there's a docker mirror configured
run("cat /etc/docker/daemon.json 2>/dev/null || echo 'no daemon.json'")

# Check other common registries that might be accessible
run("curl -sI --connect-timeout 5 https://quay.io 2>&1 | head -3")
run("curl -sI --connect-timeout 5 https://ghcr.io 2>&1 | head -3")

ssh.close()
