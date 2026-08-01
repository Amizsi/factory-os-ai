# Download missing Python packages as wheels for offline transfer
import subprocess, sys

pkgs = [
    "dj-rest-auth>=5.0",
    "django-allauth>=0.57",  # just in case apt version is old
    "django-cors-headers>=4.0",
    "drf-spectacular>=0.27",
    "django-filter>=23.0",
    "django-timezone-field>=5.0",
    "django-celery-beat",
    "qrcode>=7.4",
    "tablib>=3.5",
]

outdir = "C:\\Users\\EXOLAP\\Desktop\\factoryos_v2\\wheels"
import os
os.makedirs(outdir, exist_ok=True)

print(f"Downloading wheels to {outdir}...")
for pkg in pkgs:
    print(f"\n--- {pkg} ---")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "download", pkg, "--dest", outdir],
        capture_output=True, text=True
    )
    if result.returncode == 0:
        print(result.stdout[-200:])
    else:
        print(f"ERROR: {result.stderr[:500]}")
        print(f"STDOUT: {result.stdout[-500:]}")

print("\nDone! Files:")
for f in os.listdir(outdir):
    print(f"  {f} ({os.path.getsize(os.path.join(outdir, f))} bytes)")
