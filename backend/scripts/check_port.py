import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=15):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

# Check config directory of v2
print("=== v2 config directory ===")
rc, out, err = run("ls -la /root/factoryos_v2/config/")
print(out[:500])

# Check what gunicorn is on port 8002
print("\n=== Find what uses port 8002 ===")
rc, out, err = run("fuser 8002/tcp 2>/dev/null; ss -tlnp | grep 8002 | head -5", 10)
print(out[:300])

# Check the v1 gunicorn setup
print("\n=== v1 gunicorn on port 8000 ===")
rc, out, err = run("ps aux | grep 'gunicorn.*8000' | grep -v grep", 10)
print(out[:200])

# Check if there are other gunicorns
print("\n=== All gunicorn processes ===")
rc, out, err = run("ps aux | grep gunicorn | grep -v grep", 10)
for line in out.split('\n'):
    print(f"  {line[:150]}")

# Check v1's config for 8002
print("\n=== How 8002 is configured in v1 ===")
rc, out, err = run("cat /etc/systemd/system/factoryos-v2-api.service 2>/dev/null; echo '---'; find /etc/systemd -name '*.service' | xargs grep -l '8002' 2>/dev/null", 10)
print(out[:500])

ssh.close()
