import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

cmds = [
    "apt-cache search docker | grep -E '^docker ' | head -5",
    "apt-cache search docker | grep -i 'docker.io' | head -5",
    "apt-cache search docker-compose | head -5",
    "apt-cache search containerd | head -5",
    "which pip pip3 python3 2>/dev/null",
    "dpkg -l | grep -i docker 2>/dev/null | head -10",
    "ls /root/factoryos/ -la",
]

for cmd in cmds:
    print(f"\n$ {cmd}")
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=15)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    if out:
        print(out)
    err = stderr.read().decode().strip()
    if err:
        print(f"ERR: {err}")

ssh.close()
