import paramiko, sys

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
try:
    ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=20)
    print("Connected OK", flush=True)
    
    stdin, stdout, stderr = ssh.exec_command("echo 'alive'", timeout=10)
    out = stdout.read().decode(errors='replace').strip()
    print(f"Reply: {out}", flush=True)
    
    # Quick network check - just these two
    stdin, stdout, stderr = ssh.exec_command("timeout 3 curl -sI --connect-timeout 3 https://google.com 2>&1 | head -3 || echo 'fail'", timeout=15)
    out = stdout.read().decode(errors='replace').strip()
    print(f"Curl google: {out[:200]}", flush=True)
    
    stdin, stdout, stderr = ssh.exec_command("timeout 3 bash -c 'cat /etc/resolv.conf' 2>/dev/null", timeout=10)
    out = stdout.read().decode(errors='replace').strip()
    print(f"DNS: {out[:200]}", flush=True)
    
    stdin, stdout, stderr = ssh.exec_command("env | grep -i proxy", timeout=5)
    out = stdout.read().decode(errors='replace').strip()
    print(f"Proxy env: {out or 'none'}", flush=True)
    
    ssh.close()
    print("Done", flush=True)
except Exception as e:
    print(f"ERROR: {e}", flush=True)
    sys.exit(1)
