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

# Check gunicorn service full env and command
print("=== Gunicorn service file ===")
rc, out, err = run("cat /etc/systemd/system/factoryos-v2-api.service")
print(out[:1000])

# Try to import settings directly 
print("\n=== Direct settings import test ===")
rc, out, err = run("cd /root/factoryos_v2 && set -a && source .env && set +a && /root/factoryos_v2/venv/bin/python3 -c \"import os; print('DJANGO_SETTINGS_MODULE:', os.environ.get('DJANGO_SETTINGS_MODULE', 'NOT SET'))\" 2>&1", 10)
print(out[:200])

# Check what manage.py calls
print("\n=== manage.py contents ===")
rc, out, err = run("cat /root/factoryos_v2/manage.py | head -20")
print(out)

# Check for DJANGO_SETTINGS_MODULE in .env
print("\n=== DJANGO_SETTINGS_MODULE in .env ===")
rc, out, err = run("grep -i 'DJANGO_SETTINGS\\|SETTINGS' /root/factoryos_v2/.env")
print(out[:200] if out else "(not found in .env)")

# Check if there's a config/settings.py or factoryos/settings.py
print("\n=== Settings files ===")
rc, out, err = run("find /root/factoryos_v2 -maxdepth 4 -name 'settings*.py' -type f 2>/dev/null")
print(out[:500])

ssh.close()
