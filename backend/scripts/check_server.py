import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

cmds = [
    "cat /etc/os-release 2>/dev/null | head -5",
    "uname -a",
    "docker --version 2>/dev/null || echo 'Docker not installed'",
    "docker compose version 2>/dev/null || echo 'Docker Compose not installed'",
    "ss -tlnp | grep -E ':(80|443|8000|8080|3000|5432|6379) '",
    "free -h | head -2",
    "df -h / | tail -1",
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
