import paramiko, socket, sys

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=15):
    print(f"\n$ {cmd}")
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        rc = stdout.channel.recv_exit_status()
        out = stdout.read().decode(errors='replace').strip()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:2000])
        if err: print(f"ERR: {err[:300]}")
    except Exception as e:
        print(f"TIMEOUT/ERROR: {e}")

run("ip route show default", 10)
run("cat /etc/resolv.conf 2>/dev/null", 5)
run("env | grep -i proxy 2>/dev/null", 5)
run("cat /etc/apt/apt.conf.d/*.conf 2>/dev/null | grep -i proxy", 5)
run("cat /etc/environment 2>/dev/null", 5)
run("cat /etc/docker/daemon.json 2>/dev/null || echo 'no daemon.json'", 5)
run("ufw status 2>/dev/null || echo 'no ufw'", 5)

# Quick internet check
run("ping -c 1 -W 2 8.8.8.8 2>&1", 10)
run("ping -c 1 -W 2 1.1.1.1 2>&1", 10)
run("nslookup google.com 2>&1 | head -5", 10)
run("curl -sI --connect-timeout 5 https://google.com 2>&1 | head -3", 15)

ssh.close()
