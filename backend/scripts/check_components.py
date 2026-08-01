import paramiko

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

# Check what component files exist
print("=== Components ===")
rc, out, err = run(f"find {REMOTE_DIR}/frontend/src/components -type f 2>/dev/null | sort")
print(out[:2000] if out else "(none found)")

print("\n=== Full src structure ===")
rc, out, err = run(f"find {REMOTE_DIR}/frontend/src -type f -name '*.tsx' -o -name '*.ts' -o -name '*.css' 2>/dev/null | sort")
print(out[:3000])

print("\n=== Files that import button/input/app-shell ===")
rc, out, err = run(f"grep -rn \"@/components/\" {REMOTE_DIR}/frontend/src/ 2>/dev/null | head -30")
print(out[:2000])

print("\n=== package.json dependencies ===")
rc, out, err = run(f"cat {REMOTE_DIR}/frontend/package.json")
print(out[:3000])

ssh.close()
