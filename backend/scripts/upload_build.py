import paramiko, os, zipfile, io, time

HOST = "87.107.146.212"
PORT = 9011
USER = "root"
PASSWORD = "lfs44145"
REMOTE_DIR = "/root/factoryos_v2"

LOCAL_FRONTEND = "C:\\Users\\EXOLAP\\Desktop\\factoryos_v2\\frontend"
STANDALONE_DIR = os.path.join(LOCAL_FRONTEND, ".next", "standalone")
PUBLIC_DIR = os.path.join(LOCAL_FRONTEND, "public")

ssh = paramiko.SSHClient()
ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
ssh.connect(HOST, port=PORT, username=USER, password=PASSWORD, look_for_keys=False, allow_agent=False, timeout=30)

def run(cmd, timeout=30):
    stdin, stdout, stderr = ssh.exec_command(cmd, timeout=timeout)
    rc = stdout.channel.recv_exit_status()
    out = stdout.read().decode(errors='replace').strip()
    err = stderr.read().decode(errors='replace').strip()
    return rc, out, err

def zipdir(path):
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
        for root, dirs, files in os.walk(path):
            for f in files:
                fpath = os.path.join(root, f)
                arcname = os.path.relpath(fpath, os.path.dirname(path))
                zf.write(fpath, arcname)
    return buf.getvalue()

sftp = ssh.open_sftp()

# 1. Upload standalone.zip
print("[1] Zipping standalone directory...")
zip_data = zipdir(STANDALONE_DIR)
print(f"  Standalone: {len(zip_data)/1024/1024:.1f} MB")

print("[2] Uploading standalone.zip...")
with sftp.open(f"{REMOTE_DIR}/frontend/standalone.zip", "wb") as f:
    f.write(zip_data)
print("  Done.")

# 2. Extract on server
print("[3] Extracting on server...")
run(f"cd {REMOTE_DIR}/frontend && rm -rf .next/standalone && mkdir -p .next && unzip -q standalone.zip -d .next/ && rm standalone.zip", 60)
print("  Done.")

# 3. Upload public/ if needed
print("[4] Checking if public/ needs update...")
rc, out, _ = run(f"ls {REMOTE_DIR}/frontend/public/ 2>/dev/null | wc -l", 5)
public_count = int(out.strip())
if public_count < 5:
    print(f"  Public dir has only {public_count} files, uploading...")
    zip_data = zipdir(PUBLIC_DIR)
    with sftp.open(f"{REMOTE_DIR}/frontend/public.zip", "wb") as f:
        f.write(zip_data)
    run(f"cd {REMOTE_DIR}/frontend && rm -rf public && unzip -q public.zip && rm public.zip", 30)
    print("  Done.")
else:
    print(f"  Public dir already has {public_count} files, skipping.")

sftp.close()

# 4. Verify standalone
print("[5] Verifying standalone...")
rc, out, err = run(f"ls -la {REMOTE_DIR}/frontend/.next/standalone/server.js", 5)
print(f"  server.js: {'OK' if rc==0 else 'MISSING'}")
rc, out, err = run(f"ls {REMOTE_DIR}/frontend/.next/standalone/.next/server/ 2>/dev/null | head -3", 5)
print(f"  .next/server: {'OK' if out else 'MISSING'}")

# 5. Restart service
print("[6] Restarting frontend service...")
run("systemctl daemon-reload", 10)
run("systemctl restart factoryos-v2-frontend", 10)
time.sleep(3)

# 6. Check status
print("[7] Checking service status...")
rc, out, err = run("systemctl status factoryos-v2-frontend --no-pager | head -20", 10)
print(out)

# 7. Test endpoints
print("[8] Testing endpoints...")
time.sleep(3)
rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/", 10)
print(f"  GET / -> HTTP {out}")
rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/admin/", 10)
print(f"  GET /admin/ -> HTTP {out}")
rc, out, err = run("curl -s -o /dev/null -w '%{http_code}' http://127.0.0.1:9090/api/docs/", 10)
print(f"  GET /api/docs/ -> HTTP {out}")

ssh.close()
