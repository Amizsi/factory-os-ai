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
        out = stdout.read().decode(errors='replace').strip()
        rc = stdout.channel.recv_exit_status()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:2000])
        if err: print(f"ERR: {err[:300]}")
        return rc, out
    except Exception as e:
        print(f"ERROR: {e}")
        return -1, ""

print("=== Server Status ===")
run("python3 -c 'import django; print(\"Django\", django.VERSION)'", 10)
run("python3 -c 'import dj_rest_auth; print(\"dj_rest_auth OK\")'", 10)
run("systemctl is-active factoryos-v2-api factoryos-v2-frontend", 10)
run("systemctl status factoryos-v2-api --no-pager -l 2>&1 | head -10", 10)
run("curl -s -o /dev/null -w 'API direct: %{http_code}' http://127.0.0.1:8002/api/ 2>/dev/null; echo ''", 10)
run("ls /root/factoryos_v2/frontend/.next/ 2>/dev/null | head -5 || echo '.next not found'", 10)
run("ls /root/factoryos_v2/frontend/node_modules/.package-lock.json 2>/dev/null || echo 'no node_modules'", 10)
run("ps aux | grep -E 'gunicorn.*8002|node.*server' | grep -v grep | head -5", 10)

ssh.close()
