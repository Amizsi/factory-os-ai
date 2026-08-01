import paramiko, socket

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

# Check what ports are free
for p in [3000, 5000, 7070, 8081, 8090, 8443, 8888, 9000, 9090, 9999]:
    stdin, stdout, stderr = ssh.exec_command(f"ss -tlnp | grep ':{p} '", timeout=5)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode().strip()
    status = "IN USE" if out else "FREE"
    print(f"  Port {p}: {status}")

# Also check if /root/factoryos exists
stdin, stdout, stderr = ssh.exec_command("ls -la /root/factoryos/ 2>/dev/null | head -5", timeout=5)
out = stdout.read().decode().strip()
print(f"\n/root/factoryos/: {'EXISTS' if out else 'NOT FOUND'}")

# Check /root/factoryos_v2 (our new one)
stdin, stdout, stderr = ssh.exec_command("ls -la /root/factoryos_v2/ 2>/dev/null | head -5", timeout=5)
out = stdout.read().decode().strip()
print(f"/root/factoryos_v2/: {'EXISTS' if out else 'NOT FOUND'}")

# Check nginx config for original
stdin, stdout, stderr = ssh.exec_command("ls /etc/nginx/conf.d/ 2>/dev/null; ls /etc/nginx/sites-enabled/ 2>/dev/null", timeout=5)
out = stdout.read().decode().strip()
print(f"Nginx configs: {out if out else 'checking...'}")

# Full nginx config
stdin, stdout, stderr = ssh.exec_command("cat /etc/nginx/conf.d/default.conf 2>/dev/null || cat /etc/nginx/sites-enabled/default 2>/dev/null", timeout=5)
out = stdout.read().decode().strip()
print(f"\nNginx config:\n{out[:2000] if out else 'Not found'}")

ssh.close()
