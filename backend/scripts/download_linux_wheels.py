"""Download wheels for Linux x86_64 + Python 3.10"""
import subprocess, sys, os

outdir = "C:\\Users\\EXOLAP\\Desktop\\factoryos_v2\\wheels_linux"
os.makedirs(outdir, exist_ok=True)

# Only packages NOT available via apt on Ubuntu 22.04
pkgs = [
    "dj-rest-auth>=5.0",
    "python-decouple>=3.8",
    "pyotp>=2.8",
]

print(f"Downloading Linux wheels to {outdir}...")
print("="*60)

for pkg in pkgs:
    print(f"\n--- {pkg} ---")
    result = subprocess.run(
        [sys.executable, "-m", "pip", "download",
         "--only-binary", ":all:",
         "--platform", "manylinux2014_x86_64",
         "--python-version", "3.10",
         "--dest", outdir,
         pkg],
        capture_output=True, text=True
    )
    if result.returncode != 0:
        # Try without --only-binary (source dist)
        print(f"No binary wheel, trying source...")
        result = subprocess.run(
            [sys.executable, "-m", "pip", "download",
             "--no-binary", ":all:",
             "--platform", "manylinux2014_x86_64", 
             "--python-version", "3.10",
             "--dest", outdir,
             pkg],
            capture_output=True, text=True
        )
        if result.returncode != 0:
            # Final try - no platform restriction
            print(f"No platform-specific, trying generic...")
            result = subprocess.run(
                [sys.executable, "-m", "pip", "download",
                 "--dest", outdir, pkg],
                capture_output=True, text=True
            )
    
    if result.returncode == 0:
        print(result.stdout[-300:])
    else:
        print(f"ERROR: {result.stderr[:500]}")

print("\n" + "="*60)
print("Downloaded files:")
for f in sorted(os.listdir(outdir)):
    print(f"  {f} ({os.path.getsize(os.path.join(outdir, f))} bytes)")

# Create a requirements.txt for offline install
with open(os.path.join(outdir, "requirements.txt"), "w") as f:
    for whl in os.listdir(outdir):
        if whl.endswith(('.whl', '.tar.gz')):
            f.write(f"{whl}\n")
print(f"\nRequirements file created at {outdir}\\requirements.txt")
