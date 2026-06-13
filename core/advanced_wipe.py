# advanced_wipe.py
import subprocess
import platform
import os

def get_os():
    return platform.system()

def is_windows():
    return get_os() == "Windows"

def is_linux():
    return get_os() == "Linux"

# ------------------- Intel Advanced Wipe (Windows) -------------------
def intel_advanced_wipe(drive_index="0"):
    try:
        subprocess.run(
            ["intelmas", "set", "-intelssd", drive_index, "MaximumLBA=native"],
            check=True, capture_output=True, text=True
        )
        subprocess.run(
            ["intelmas", "start", "-sanitize", "-intelssd", drive_index],
            check=True, capture_output=True, text=True
        )
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Intel wipe failed: {e.stdout}\n{e.stderr}")
        return False

# ------------------- Samsung Advanced Wipe (Windows) -------------------
def samsung_advanced_wipe(device=None):
    try:
        magician = os.path.join(os.path.dirname(__file__), "vendor_tools", "SamsungMagician.exe")
        if not os.path.exists(magician):
            print("[ERROR] Samsung Magician not found.")
            return False
        result = subprocess.run([magician, "/secureerase"], check=True, capture_output=True, text=True)
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Samsung wipe failed: {e.stdout}\n{e.stderr}")
        return False

# ------------------- Linux Advanced Wipe -------------------
def linux_advanced_wipe(device):
    try:
        subprocess.run(["hdparm", "--yes-i-know-what-i-am-doing", "--dco-restore", device], check=True, capture_output=True, text=True)
        subprocess.run(["hdparm", "-N", "p0", device], check=True, capture_output=True, text=True)
        subprocess.run(["hdparm", "--security-erase", "NULL", device], check=True, capture_output=True, text=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Linux advanced wipe failed: {e.stdout}\n{e.stderr}")
        return False

# ------------------- Dispatcher -------------------
def advanced_secure_wipe(vendor="Unknown", device=None, drive_index=None):
    if vendor.lower() == "intel" and is_windows():
        return intel_advanced_wipe(drive_index or "0")
    elif vendor.lower() == "samsung" and is_windows():
        return samsung_advanced_wipe(device)
    elif is_linux() and device:
        return linux_advanced_wipe(device)
    else:
        print(f"[ERROR] Unsupported vendor/OS: {vendor}")
        return False
