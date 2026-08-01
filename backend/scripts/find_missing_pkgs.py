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
        rc = stdout.channel.recv_exit_status()
        out = stdout.read().decode(errors='replace').strip()
        err = stderr.read().decode(errors='replace').strip()
        if out: print(out[:2000])
        if err: print(f"ERR: {err[:300]}")
    except Exception as e:
        print(f"  ERROR: {e}")

searches = [
    "cors", "allauth", "spectacular", "openapi", "swagger",
    "django-filter", "python3-django-cors", "python3-django-allauth",
    "python3-drf", "python3-django-filter",
]
for s in searches:
    print(f"\n--- Search: {s} ---")
    run(f"apt-cache search {s} 2>/dev/null | grep -i 'python3\|django' | head -10", 10)

# Also check if pip3 install works with the apt packages (using system pip)
print("\n--- pip install test (no internet) ---")
run("pip3 install --no-index django-cors-headers 2>&1 | head -5 || echo 'no-index fail'", 10)

# Check if we can create a venv with system site packages
print("\n--- Python version ---")
run("python3 --version; python3 -m venv --help 2>/dev/null | head -2", 5)

ssh.close()
