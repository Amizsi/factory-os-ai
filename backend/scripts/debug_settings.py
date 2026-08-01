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

# Full traceback of migration failure
print("=== Full error trace ===")
rc, out, err = run("cd /root/factoryos_v2 && set -a && source .env && set +a && /root/factoryos_v2/venv/bin/python3 -c \"import os; os.environ['DJANGO_SETTINGS_MODULE']='config.settings.dev'; import django; django.setup()\" 2>&1", 15)
print(out[:3000])

# Try importing settings directly
print("\n=== Direct import test ===")
rc, out, err = run("cd /root/factoryos_v2 && /root/factoryos_v2/venv/bin/python3 -c \"import sys; sys.path.insert(0, '.'); from config.settings import dev\" 2>&1", 15)
print(out[:2000])

# Check what config/__init__.py has
print("\n=== config/__init__.py ===")
rc, out, err = run("cat /root/factoryos_v2/config/__init__.py")
print(out)

# Check settings/__init__.py
print("\n=== settings/__init__.py ===")
rc, out, err = run("cat /root/factoryos_v2/config/settings/__init__.py")
print(out)

# Check dev.py for imports
print("\n=== dev.py ===")
rc, out, err = run("cat /root/factoryos_v2/config/settings/dev.py")
print(out[:2000])

# Check base.py imports
print("\n=== base.py first 50 lines ===")
rc, out, err = run("head -50 /root/factoryos_v2/config/settings/base.py")
print(out[:2000])

ssh.close()
