# this is wipe_tool.py
import platform
import subprocess
import psutil
import shutil
import os
import ctypes

# ------------------- OS Detection -------------------
def get_os():
    """Return the current operating system name."""
    return platform.system()

def is_windows():
    return get_os() == "Windows"

def is_linux():
    return get_os() == "Linux"

def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False

# ------------------- SSD Vendor Detection -------------------
def detect_ssd_vendor(device_path):
    system = get_os()
    try:
        if system == "Windows":
            result = subprocess.run(
                ["wmic", "diskdrive", "get", "Model,MediaType"],
                capture_output=True, text=True, check=True
            )
            for line in result.stdout.splitlines():
                if device_path.replace("\\\\.\\", "") in line.replace(" ", "").replace("\\", ""):
                    if "intel" in line.lower():
                        return "Intel"
                    elif "samsung" in line.lower():
                        return "Samsung"
            return "Unknown"
        else:  # Linux / macOS
            if shutil.which("smartctl"):
                result = subprocess.run(
                    ["smartctl", "-i", device_path],
                    capture_output=True, text=True
                )
                for line in result.stdout.splitlines():
                    if "Model Family" in line or "Device Model" in line:
                        model = line.split(":", 1)[-1].strip()
                        if "intel" in model.lower():
                            return "Intel"
                        elif "samsung" in model.lower():
                            return "Samsung"
            return "Unknown"
    except Exception:
        return "Unknown"

# ------------------- List Disks -------------------
def list_disks():
    disks = []
    try:
        if is_windows():
            result = subprocess.run(
                ["wmic", "diskdrive", "get", "DeviceID,Model,MediaType,Size"],
                capture_output=True, text=True, check=True
            )
            lines = [l.strip() for l in result.stdout.splitlines() if l.strip() and "DeviceID" not in l]
            for line in lines:
                parts = line.split()
                device_id = parts[0]
                model = " ".join(parts[1:-2]) if len(parts) > 3 else "Unknown"
                media_type = parts[-2]
                size = parts[-1] if parts[-1].isdigit() else "Unknown"
                vendor = "Unknown"
                disk_type = "HDD"
                if "ssd" in media_type.lower() or "solid state" in model.lower():
                    disk_type = "SSD"
                    if "intel" in model.lower():
                        vendor = "Intel"
                    elif "samsung" in model.lower():
                        vendor = "Samsung"
                disks.append({
                    "name": device_id,
                    "mount": "",
                    "vendor": vendor,
                    "disk_type": disk_type,
                    "size": size,
                    "type": "disk"
                })
        else:  # Linux
            for partition in psutil.disk_partitions(all=True):
                device = partition.device
                try:
                    usage = psutil.disk_usage(partition.mountpoint)
                    size = usage.total
                except Exception:
                    size = 0
                vendor = detect_ssd_vendor(device)
                disk_type = "SSD" if vendor != "Unknown" else "HDD"
                disks.append({
                    "name": device,
                    "mount": partition.mountpoint,
                    "vendor": vendor,
                    "disk_type": disk_type,
                    "size": size,
                    "type": "disk"
                })
    except Exception as e:
        print(f"[ERROR] Failed to list disks: {e}")
    return disks

# ------------------- Import Advanced Wipe -------------------
from .advanced_wipe import advanced_secure_wipe as adv_wipe  # FIXED IMPORT

# ------------------- Secure Wipe (Normal) -------------------
def secure_wipe(device_dict, passes=1):
    device = device_dict.get("name") or device_dict.get("mount")
    disk_type = device_dict.get("disk_type", "HDD")
    vendor = device_dict.get("vendor", "Unknown")

    try:
        # Intel SSD (Windows)
        if disk_type == "SSD" and "intel" in vendor.lower() and is_windows():
            intel_tool = os.path.join(os.path.dirname(__file__), "..", "vendor_tools", "intelmas.exe")
            if os.path.exists(intel_tool):
                print(f"Executing: {intel_tool} delete -nvme {device}")
                result = subprocess.run([intel_tool, "delete", "-nvme", device], check=True)
                return result.returncode == 0
            else:
                print("Intel tool not found.")
                return False

        # Samsung SSD (Windows)
        if disk_type == "SSD" and "samsung" in vendor.lower() and is_windows():
            samsung_tool = os.path.join(os.path.dirname(__file__), "..", "vendor_tools", "SamsungMagician.exe")
            if os.path.exists(samsung_tool):
                print(f"Executing: {samsung_tool} /secureerase")
                result = subprocess.run([samsung_tool, "/secureerase"], check=True)
                return result.returncode == 0
            else:
                print("Samsung tool not found.")
                return False

        # Folder or HDD wipe
        if is_windows():
            sdelete_path = os.path.join(os.path.dirname(__file__), "sdelete64.exe")
            if not os.path.exists(sdelete_path):
                sdelete_path = os.path.join(os.path.dirname(__file__), "sdelete.exe")
            if os.path.exists(sdelete_path):
                print(f"Executing: {sdelete_path} -p {passes} -s -q {device}")
                result = subprocess.run([sdelete_path, "-p", str(passes), "-s", "-q", device],
                                        capture_output=True, text=True)
                return result.returncode == 0
            else:
                print("SDelete not found.")
                return False
        elif is_linux():
            print(f"Executing: shred -n {passes} -v -u {device}")
            result = subprocess.run(["shred", "-n", str(passes), "-v", "-u", device],
                                    capture_output=True, text=True)
            return result.returncode == 0
        else:
            return False

    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Wipe command failed: {e}")
        return False
    except Exception as e:
        print(f"[ERROR] Wipe failed: {e}")
        return False

# ------------------- Advanced Secure Wipe (Wrapper) -------------------
def advanced_secure_wipe(device_dict, passes=1):
    return adv_wipe(device_dict, passes)
