import os
import platform
import subprocess

# ------------------- OS Detection -------------------
def get_os():
    return platform.system()

def is_windows():
    return get_os() == "Windows"

def is_linux():
    return get_os() == "Linux"

def is_android():
    return "ANDROID_BOOTLOGO" in os.environ or "ANDROID_ROOT" in os.environ

# ------------------- Android / Python -------------------
def python_advanced_delete(target, passes=3):
    import shutil, random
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
                    python_advanced_delete(os.path.join(root, name), passes)
                for name in dirs:
                    os.rmdir(os.path.join(root, name))
            os.rmdir(target)
        return True
    except Exception as e:
        print(f"[ERROR] Advanced delete failed: {e}")
        return False

# ------------------- Desktop Advanced Wipe -------------------
def intel_advanced_wipe(drive_index="0"):
    try:
        subprocess.run(["intelmas", "set", "-intelssd", drive_index, "MaximumLBA=native"],
                       check=True, capture_output=True, text=True)
        subprocess.run(["intelmas", "start", "-sanitize", "-intelssd", drive_index],
                       check=True, capture_output=True, text=True)
        return True
    except Exception as e:
        print(f"[ERROR] Intel advanced wipe failed: {e}")
        return False

def samsung_advanced_wipe(device=None):
    try:
        magician = os.path.join(os.path.dirname(__file__), "vendor_tools", "SamsungMagician.exe")
        if not os.path.exists(magician):
            print("[ERROR] Samsung Magician not found.")
            return False
        result = subprocess.run([magician, "/secureerase"], check=True, capture_output=True, text=True)
        return result.returncode == 0
    except Exception as e:
        print(f"[ERROR] Samsung advanced wipe failed: {e}")
        return False

def linux_advanced_wipe(device):
    try:
        subprocess.run(["hdparm", "--yes-i-know-what-i-am-doing", "--dco-restore", device],
                       check=True, capture_output=True, text=True)
        subprocess.run(["hdparm", "-N", "p0", device],
                       check=True, capture_output=True, text=True)
        subprocess.run(["hdparm", "--security-erase", "NULL", device],
                       check=True, capture_output=True, text=True)
        return True
    except Exception as e:
        print(f"[ERROR] Linux advanced wipe failed: {e}")
        return False

# ------------------- Dispatcher -------------------
def advanced_secure_wipe(device_dict, passes=3):
    """
    Desktop uses vendor advanced wipe, Android uses python overwrite
    """
    target = device_dict.get("name") or device_dict.get("mount")
    vendor = device_dict.get("vendor", "Unknown")

    if is_android():
        return python_advanced_delete(target, passes)
    elif vendor.lower() == "intel" and is_windows():
        return intel_advanced_wipe()
    elif vendor.lower() == "samsung" and is_windows():
        return samsung_advanced_wipe(target)
    elif is_linux() and target:
        return linux_advanced_wipe(target)
    else:
        print(f"[ERROR] Unsupported OS/vendor: {vendor}")
        return False
