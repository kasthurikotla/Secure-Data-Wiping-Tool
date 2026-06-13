# advanced_wipe.py
import subprocess
import platform
import os
import shutil

def get_os():
    return platform.system()

def is_windows():
    return get_os() == "Windows"

def is_linux():
    return get_os() == "Linux"

# ------------------- Intel Advanced Wipe -------------------
def intel_advanced_wipe(drive_index="0"):
    """
    Perform HPA/DCO restore and secure erase on Intel SSDs (Windows only).
    drive_index: The index from "intelmas show -intelssd".
    """
    try:
        # Step 1: Restore Maximum LBA (clear HPA)
        subprocess.run(
            ["intelmas", "set", "-intelssd", drive_index, "MaximumLBA=native"],
            check=True
        )
        print(f"[INFO] Intel HPA cleared for drive {drive_index}")

        # Step 2: Secure erase (sanitize)
        subprocess.run(
            ["intelmas", "start", "-sanitize", "-intelssd", drive_index],
            check=True
        )
        print(f"[INFO] Intel SSD {drive_index} securely sanitized.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Intel advanced wipe failed: {e}")
        return False

# ------------------- Samsung Advanced Wipe -------------------
def samsung_advanced_wipe(drive_path=None):
    """
    Perform secure erase with HPA/DCO clearing for Samsung SSDs (Windows only).
    """
    try:
        magician = os.path.join(os.path.dirname(__file__), "vendor_tools", "SamsungMagician.exe")
        if not os.path.exists(magician):
            print("[ERROR] Samsung Magician CLI not found.")
            return False

        # Typically Samsung Magician handles hidden areas internally during secure erase
        result = subprocess.run([magician, "/secureerase"], check=True)
        print(f"[INFO] Samsung advanced wipe completed with exit code {result.returncode}")
        return result.returncode == 0
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Samsung advanced wipe failed: {e}")
        return False

# ------------------- Linux Advanced Wipe -------------------
def linux_advanced_wipe(device):
    """
    Perform HPA/DCO restore and secure erase on Linux drives.
    device: Path to the block device, e.g., /dev/sda
    """
    try:
        # Step 1: Restore DCO
        subprocess.run(["hdparm", "--yes-i-know-what-i-am-doing", "--dco-restore", device], check=True)
        print(f"[INFO] DCO restored on {device}")

        # Step 2: Reset HPA to native max
        subprocess.run(["hdparm", "-N", "p0", device], check=True)
        print(f"[INFO] HPA cleared on {device}")

        # Step 3: Secure erase (sanitize)
        subprocess.run(["hdparm", "--security-erase", "NULL", device], check=True)
        print(f"[INFO] Secure erase completed on {device}")

        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Linux advanced wipe failed: {e}")
        return False

# ------------------- Dispatcher -------------------
def advanced_secure_wipe(vendor="Unknown", device=None, drive_index=None):
    """
    Unified dispatcher for advanced wipe.
    vendor: 'Intel', 'Samsung', 'Linux'
    """
    if vendor.lower() == "intel" and is_windows():
        return intel_advanced_wipe(drive_index or "0")
    elif vendor.lower() == "samsung" and is_windows():
        return samsung_advanced_wipe(device)
    elif is_linux():
        return linux_advanced_wipe(device)
    else:
        print(f"[ERROR] Unsupported vendor/OS for advanced wipe: {vendor}")
        return False
