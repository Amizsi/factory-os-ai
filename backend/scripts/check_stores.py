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

# Check what stores exist
print("=== Stores ===")
rc, out, err = run(f"find {REMOTE_DIR}/frontend/src/stores -type f 2>/dev/null | sort")
print(out[:500])

# Check what lib exists
print("\n=== Lib files ===")
rc, out, err = run(f"find {REMOTE_DIR}/frontend/src/lib -type f 2>/dev/null | sort")
print(out[:500])

# Check button.tsx imports
print("\n=== button.tsx ===")
rc, out, err = run(f"head -15 {REMOTE_DIR}/frontend/src/components/ui/button.tsx")
print(out[:500])

# Check full build errors
print("\n=== All build errors ===")
rc, out, err = run(f"grep 'Module not found\\|Can\\|resolve\\|Failed' {REMOTE_DIR}/frontend/build3.log")
print(out[:2000])

# Check file permissions
print("\n=== Permissions check ===")
rc, out, err = run(f"ls -la {REMOTE_DIR}/frontend/src/components/ui/button.tsx {REMOTE_DIR}/frontend/src/components/ui/input.tsx {REMOTE_DIR}/frontend/src/components/layout/app-shell.tsx")
print(out[:500])

# Check if next-env.d.ts exists (needed for tsconfig)
print("\n=== next-env.d.ts ===")
rc, out, err = run(f"ls -la {REMOTE_DIR}/frontend/next-env.d.ts 2>/dev/null; cat {REMOTE_DIR}/frontend/next-env.d.ts 2>/dev/null")
print(out[:200])

# Check node_modules for react-hook-form etc
print("\n=== node_modules check ===")
rc, out, err = run(f"ls -d {REMOTE_DIR}/frontend/node_modules/react 2>/dev/null && echo 'react OK' || echo 'react MISSING'")
print(out[:200])

ssh.close()
