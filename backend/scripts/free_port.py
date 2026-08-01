import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

# Check settings dir
print("=== Settings directory ===")
rc, out, err = run("ls -la /root/factoryos_v2/config/settings/")
print(out[:500])

# Check v2 wsgi.py
print("\n=== v2 wsgi.py ===")
rc, out, err = run("cat /root/factoryos_v2/config/wsgi.py")
print(out[:200])

# Check v2's gunicorn in venv
print("\n=== v2 venv gunicorn ===")
rc, out, err = run("ls -la /root/factoryos_v2/venv/bin/gunicorn 2>/dev/null || echo 'NOT FOUND'")
print(out[:100])

# Kill stale processes on 8002
print("\n=== Killing stale processes on port 8002 ===")
rc, out, err = run("fuser -k 8002/tcp 2>&1", 10)
print(out[:200])

# Verify port is free
print("\n=== Verify port is free ===")
rc, out, err = run("ss -tlnp | grep 8002 || echo 'PORT FREE'")
print(out[:200])

# Check what other gunicorns are on other ports
print("\n=== All gunicorn listeners ===")
rc, out, err = run("ss -tlnp | grep gunicorn", 10)
print(out[:300])

ssh.close()
