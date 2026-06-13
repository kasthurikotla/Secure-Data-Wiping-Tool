import os
import shutil
import platform
import subprocess
import ctypes
import random

from .advanced_wipe import advanced_secure_wipe as adv_wipe

# ------------------- OS Detection -------------------
def get_os():
    return platform.system()

def is_windows():
    return get_os() == "Windows"

def is_linux():
    return get_os() == "Linux"

def is_android():
    # On Android, platform.system() returns 'Linux', so use an environment check
    return "ANDROID_BOOTLOGO" in os.environ or "ANDROID_ROOT" in os.environ

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

# ------------------- Normal Wipe -------------------
def python_delete(target, passes=1):
    """
    Delete files/folders with optional secure overwrite (Android / Python fallback)
    """
    try:
        if os.path.isfile(target):
            size = os.path.getsize(target)
            for _ in range(passes):
                with open(target, "wb") as f:
                    f.write(os.urandom(size))
            os.remove(target)
        elif os.path.isdir(target):
            for root, dirs, files in os.walk(target, topdown=False):
                for name in files:
                    python_delete(os.path.join(root, name), passes)
                for name in dirs:
                    os.rmdir(os.path.join(root, name))
            os.rmdir(target)
        return True
    except Exception as e:
        print(f"[ERROR] Failed to delete {target}: {e}")
        return False

# ------------------- Secure Wipe (Normal) -------------------
def secure_wipe(device_dict, passes=1):
    """
    Cross-platform wipe function
    """
    target = device_dict.get("name") or device_dict.get("mount")
    disk_type = device_dict.get("disk_type", "HDD")
    vendor = device_dict.get("vendor", "Unknown")

    try:
        # ----------------- Android / Python -----------------
        if is_android() or not (is_windows() or is_linux()):
            return python_delete(target, passes)

        # ----------------- Windows SSD Vendor -----------------
        if is_windows():
            # Intel SSD
            if disk_type == "SSD" and "intel" in vendor.lower():
                intel_tool = os.path.join(os.path.dirname(__file__), "..", "vendor_tools", "intelmas.exe")
                if os.path.exists(intel_tool):
                    result = subprocess.run([intel_tool, "delete", "-nvme", target], check=True)
                    return result.returncode == 0
                else:
                    print("Intel tool not found.")
                    return False

            # Samsung SSD
            if disk_type == "SSD" and "samsung" in vendor.lower():
                samsung_tool = os.path.join(os.path.dirname(__file__), "..", "vendor_tools", "SamsungMagician.exe")
                if os.path.exists(samsung_tool):
                    result = subprocess.run([samsung_tool, "/secureerase"], check=True)
                    return result.returncode == 0
                else:
                    print("Samsung tool not found.")
                    return False

            # HDD / folders
            sdelete_path = os.path.join(os.path.dirname(__file__), "sdelete64.exe")
            if not os.path.exists(sdelete_path):
                sdelete_path = os.path.join(os.path.dirname(__file__), "sdelete.exe")
            if os.path.exists(sdelete_path):
                result = subprocess.run([sdelete_path, "-p", str(passes), "-s", "-q", target],
                                        capture_output=True, text=True)
                return result.returncode == 0
            else:
                return python_delete(target, passes)

        # ----------------- Linux -----------------
        if is_linux():
            if shutil.which("shred"):
                result = subprocess.run(["shred", "-n", str(passes), "-v", "-u", target],
                                        capture_output=True, text=True)
                return result.returncode == 0
            else:
                return python_delete(target, passes)

        # Fallback
        return python_delete(target, passes)

    except Exception as e:
        print(f"[ERROR] Wipe failed: {e}")
        return False

# ------------------- Advanced Secure Wipe (Wrapper) -------------------
def advanced_secure_wipe(device_dict, passes=3):
    """
    Dispatcher: Desktop uses vendor advanced wipe, Android uses python overwrite+delete
    """
    if is_android():
        return python_delete(device_dict.get("name") or device_dict.get("mount"), passes)
    else:
        return adv_wipe(device_dict, passes)
