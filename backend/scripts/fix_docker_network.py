import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=30):
    print(f"\n$ {cmd}")
    try:
        stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
        rc = stdout.channel.recv_exit_status()
        out = stdout.read().decode(errors='replace').strip()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:2000])
        if err: print(f"ERR: {err[:500]}")
        return rc, out
    except Exception as e:
        print(f"ERROR: {e}")
        return -1, ""

# 1. Check current Docker iptables rules
print("="*60)
print("CURRENT DOCKER IPTABLES RULES")
print("="*60)
run("iptables -L DOCKER -n --line-numbers", 10)
run("iptables -L DOCKER-USER -n --line-numbers", 10)

# 2. Try to ping from inside docker (test container)
print("\n" + "="*60)
print("TESTING DOCKER NETWORK")
print("="*60)
run("docker run --rm alpine ping -c 1 -W 3 8.8.8.8 2>&1 || echo 'FAIL'", 30)

# 3. Fix - insert ACCEPT rule before DROP in DOCKER chain
print("\n" + "="*60)
print("FIXING DOCKER IPTABLES (adding ACCEPT before DROP)")
print("="*60)
run("iptables -I DOCKER 1 -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT", 10)
run("iptables -I DOCKER 1 -p tcp --dport 443 -j ACCEPT", 10)
run("iptables -I DOCKER 1 -p tcp --dport 80 -j ACCEPT", 10)
run("iptables -I DOCKER 1 -p udp --dport 53 -j ACCEPT", 10)

# 4. Verify
print("\n" + "="*60)
print("UPDATED DOCKER IPTABLES RULES")
print("="*60)
run("iptables -L DOCKER -n --line-numbers", 10)

# 5. Test again
print("\n" + "="*60)
print("RETESTING DOCKER NETWORK")
print("="*60)
run("docker run --rm alpine ping -c 1 -W 3 8.8.8.8 2>&1 || echo 'FAIL'", 30)

# 6. Test pulling an image
print("\n" + "="*60)
print("TESTING DOCKER PULL")
print("="*60)
run("timeout 20 docker pull alpine:latest 2>&1 | head -10 || echo 'PULL FAILED'", 30)

ssh.close()
