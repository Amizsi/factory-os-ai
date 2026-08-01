import paramiko, sys, time, os, base64

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
LOCAL_ARCHIVE = r"C:\Users\EXOLAP\Desktop\factoryos_v2.tar.gz"
REMOTE_DIR = "/root/factoryos_v2"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())

try:
    print("Connecting...")
    ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)
    print("Connected!")
    
    # Simple test command
    stdin, stdout, stderr = ssh.exec_command("echo 'hello'", timeout=10)
    out = stdout.read().decode(errors='replace').strip()
    print(f"Echo test: '{out}'")
    
    # Check apt cache for docker
    stdin, stdout, stderr = ssh.exec_command("apt-cache show docker.io 2>/dev/null | head -5", timeout=15)
    out = stdout.read().decode(errors='replace').strip()
    print(f"\ndocker.io in repo: {'YES' if out else 'NO'}")
    if out:
        print(out[:500])
    
    # Check docker-compose-v2
    stdin, stdout, stderr = ssh.exec_command("apt-cache show docker-compose-v2 2>/dev/null | head -5", timeout=15)
    out = stdout.read().decode(errors='replace').strip()
    print(f"\ndocker-compose-v2 in repo: {'YES' if out else 'NO'}")
    if out:
        print(out[:500])
    
    # Cleanup old directory and recreate
    stdin, stdout, stderr = ssh.exec_command("rm -rf /root/factoryos_v2 && mkdir -p /root/factoryos_v2 && echo 'ready'", timeout=15)
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    print(f"\nCleanup: {out}")
    if err:
        print(f"Stderr: {err}")
    
    # Upload
    print(f"\nUploading {os.path.getsize(LOCAL_ARCHIVE)} bytes...")
    sftp = ssh.open_sftp()
    sftp.put(LOCAL_ARCHIVE, f"{REMOTE_DIR}/factoryos_v2.tar.gz")
    sftp.close()
    print("Upload done!")
    
    # Extract
    stdin, stdout, stderr = ssh.exec_command(f"cd {REMOTE_DIR} && tar xzf factoryos_v2.tar.gz && rm -f factoryos_v2.tar.gz && echo 'extracted'", timeout=60)
    out = stdout.read().decode(errors='replace').strip()
    print(f"Extract: {out}")
    
    # Create .env
    stdin, stdout, stderr = ssh.exec_command(f"cat > {REMOTE_DIR}/.env << 'EOF'\nSECRET_KEY=BQNqGU3Q-fdQ2E0RmkHZTURaHlsy2SdcbXDlQ856UUG93ppOEW2IS1g4K7QJ-_cGlZE\nDB_PASSWORD=factoryos_prod_2024\nEOF\necho 'env created'", timeout=10)
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    print(f"Env: {out}")
    if err: print(f"Err: {err}")
    
    # Create frontend .env.production
    fe = "NEXT_PUBLIC_API_URL=http://87.107.146.212:9090\nNEXT_PUBLIC_APP_NAME=FactoryOS\n"
    fe_b64 = base64.b64encode(fe.encode()).decode()
    stdin, stdout, stderr = ssh.exec_command(f"echo {fe_b64} | base64 -d > {REMOTE_DIR}/frontend/.env.production && echo 'fe env created'", timeout=10)
    out = stdout.read().decode(errors='replace').strip()
    print(f"Frontend env: {out}")
    
    # Install Docker
    print("\nInstalling Docker...")
    stdin, stdout, stderr = ssh.exec_command("docker --version 2>/dev/null || echo 'NOT_INSTALLED'", timeout=10)
    out = stdout.read().decode(errors='replace').strip()
    if 'NOT_INSTALLED' in out or 'not found' in out:
        print("Docker not installed, installing...")
        stdin, stdout, stderr = ssh.exec_command("DEBIAN_FRONTEND=noninteractive apt-get install -y docker.io containerd docker-compose-v2 2>&1", timeout=300)
        # Read in chunks
        while True:
            line = stdout.readline()
            if not line:
                break
            print(f"  {line.strip()}")
        rc = stdout.channel.recv_exit_status()
        print(f"Install exit code: {rc}")
        
        stdin, stdout, stderr = ssh.exec_command("systemctl enable docker && systemctl start docker && docker --version", timeout=30)
        out = stdout.read().decode(errors='replace').strip()
        err = stderr.read().decode(errors='replace').strip()
        print(out)
        if err: print(f"Err: {err}")
    else:
        print(f"Docker already: {out}")
    
    print("\n--- Setup complete, ready for docker compose ---")
    
except Exception as e:
    print(f"\nERROR: {e}", file=sys.stderr)
    import traceback
    traceback.print_exc()
finally:
    ssh.close()
