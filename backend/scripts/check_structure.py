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

# Full project structure
print("=== Project root structure ===")
rc, out, err = run("ls -la /root/factoryos_v2/")
print(out[:500])

# Check for any wsgi.py, urls.py, settings.py anywhere in project
print("\n=== All Python files in root ===")
rc, out, err = run("find /root/factoryos_v2 -maxdepth 3 -name '*.py' -type f | grep -v venv | grep -v node_modules | grep -v __pycache__ | sort")
print(out[:1000])

# Check gunicorn process in detail
print("\n=== Gunicorn process details ===")
rc, out, err = run("cat /proc/404096/cmdline 2>/dev/null | tr '\\0' ' '; echo; cat /proc/404113/cmdline 2>/dev/null | tr '\\0' ' '; echo; cat /proc/404114/cmdline 2>/dev/null | tr '\\0' ' '; echo; cat /proc/404115/cmdline 2>/dev/null | tr '\\0' ' '", 10)
print(out[:500])

# Check gunicorn logs
print("\n=== Gunicorn journal logs ===")
rc, out, err = run("journalctl -u factoryos-v2-api --no-pager -n 20 2>/dev/null | tail -20")
print(out[:500] if out else "(empty)")
print(f"err: {err[:200]}" if err else "")

# Check app directories
print("\n=== App directories ===")
rc, out, err = run("find /root/factoryos_v2 -maxdepth 2 -type d | grep -v venv | grep -v node_modules | grep -v __pycache__ | grep -v .next | grep -v public | sort")
print(out[:1000])

ssh.close()
