# main_gui.py

import sys
import os

# ---------------- FIX IMPORT PATH ----------------
# Add project root folder to Python path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)
# -------------------------------------------------

import shutil
import json
import subprocess
import ctypes

from PyQt6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QComboBox,
    QProgressBar, QTableWidget, QTableWidgetItem, QFileDialog, QMessageBox,
    QHeaderView, QSpinBox, QHBoxLayout
)

from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt6.QtGui import QColor, QBrush, QFont

# Now imports work correctly
from core.wipe_tool import list_disks, secure_wipe, advanced_secure_wipe, get_os, is_admin
from certs.wipe_cert import generate_certificate


# ---------------- Worker for Wiping ----------------

class WipeWorker(QThread):
    progress_update = pyqtSignal(int)
    wipe_finished = pyqtSignal(bool, dict, str)

    def __init__(self, device_dict, passes=1, mode="normal"):
        super().__init__()
        self.device_dict = device_dict
        self.passes = passes
        self.mode = mode

    def run(self):

        device = self.device_dict
        success = False

        if device['type'] == 'folder':

            try:
                total_files = sum(len(files) for _, _, files in os.walk(device['name']))
                processed = 0

                for root, _, files in os.walk(device['name']):

                    for f in files:

                        try:
                            file_path = os.path.join(root, f)
                            os.remove(file_path)

                        except Exception as e:
                            print(f"[ERROR] Could not delete {file_path}: {e}")

                        processed += 1

                        pct = int((processed / total_files) * 100) if total_files else 100
                        self.progress_update.emit(pct)

                if os.path.isdir(device['name']):
                    shutil.rmtree(device['name'])

                success = True

            except Exception as e:

                print(f"[ERROR] Folder wipe failed: {e}")
                self.wipe_finished.emit(False, device, self.mode)
                return

        else:

            if self.mode == "normal":
                success = secure_wipe(device, passes=self.passes)

            elif self.mode == "advanced":

                try:
                    success = advanced_secure_wipe(device, passes=self.passes)

                except Exception:
                    success = secure_wipe(device, passes=self.passes)

        self.progress_update.emit(100)
        self.msleep(100)
        self.wipe_finished.emit(success, device, self.mode)


# ---------------- Disk Detection Worker ----------------

class DiskDetectWorker(QThread):

    disks_detected = pyqtSignal(list)

    def run(self):

        disks = list_disks()
        self.disks_detected.emit(disks)


# ---------------- Certificate Signature Detection ----------------

def _find_matching_pdf_for_json(json_filename, certs_folder):

    base = os.path.splitext(json_filename)[0]
    candidate_pdf = os.path.join(certs_folder, base + ".pdf")

    if os.path.exists(candidate_pdf):
        return candidate_pdf

    for f in os.listdir(certs_folder):

        if f.lower().endswith(".pdf") and f.startswith(base):
            return os.path.join(certs_folder, f)

    return None


def _json_has_signature(json_path):

    try:

        with open(json_path, "r", encoding="utf-8") as jf:
            text = jf.read()
            data = json.loads(text)

    except Exception:
        return False, None

    log_data = data.get("log_data", {})

    sig_keys = [
        "signature",
        "signed_by",
        "digital_signature",
        "sig",
        "signature_value"
    ]

    for k in sig_keys:

        if k in log_data:

            val = log_data.get(k)

            if val and isinstance(val, str) and val.strip():
                return True, val.strip()

    if "signature" in text.lower():
        return True, None

    return False, None


def _pdf_has_signature(pdf_path, signature_value=None):

    try:

        with open(pdf_path, "rb") as pf:
            content = pf.read()

    except Exception:
        return False

    if signature_value:

        try:

            if signature_value.encode("utf-8") in content:
                return True

        except Exception:
            pass

    markers = [
        b"/Sig",
        b"Signature",
        b"Signed by",
        b"/Contents",
        b"Digital Signature"
    ]

    for m in markers:

        if m in content:
            return True

    return False


def _certificate_signed(json_path, certs_folder):

    json_signed, sig_val = _json_has_signature(json_path)

    pdf_path = _find_matching_pdf_for_json(
        os.path.basename(json_path),
        certs_folder
    )

    pdf_signed = False

    if pdf_path:
        pdf_signed = _pdf_has_signature(pdf_path, signature_value=sig_val)

    return bool(json_signed and pdf_signed)


# ---------------- MAIN GUI ----------------

class WipeGUI(QWidget):

    def __init__(self):

        super().__init__()

        self.setWindowTitle("SIH2K25 Secure Wipe Tool")
        self.setGeometry(300, 100, 750, 580)

        self.layout = QVBoxLayout()
        self.setLayout(self.layout)

        self.device_label = QLabel("Select Device/Folder to Wipe:")
        self.layout.addWidget(self.device_label)

        self.device_combo = QComboBox()
        self.layout.addWidget(self.device_combo)

        self.select_folder_btn = QPushButton("Select Folder")
        self.select_folder_btn.clicked.connect(self.select_folder)
        self.layout.addWidget(self.select_folder_btn)

        passes_layout = QHBoxLayout()

        self.passes_label = QLabel("Number of Passes:")
        passes_layout.addWidget(self.passes_label)

        self.passes_spin = QSpinBox()
        self.passes_spin.setMinimum(1)
        self.passes_spin.setMaximum(10)
        self.passes_spin.setValue(1)

        passes_layout.addWidget(self.passes_spin)

        self.layout.addLayout(passes_layout)

        mode_layout = QHBoxLayout()

        self.mode_label = QLabel("Wipe Mode:")
        mode_layout.addWidget(self.mode_label)

        self.mode_combo = QComboBox()
        self.mode_combo.addItems([
            "Normal Wipe",
            "Advanced Secure Erase (HPA/DCO)"
        ])

        mode_layout.addWidget(self.mode_combo)

        self.layout.addLayout(mode_layout)

        self.preview_label = QLabel("Preview: N/A")
        self.layout.addWidget(self.preview_label)

        self.wipe_btn = QPushButton("Start Wipe")
        self.wipe_btn.clicked.connect(self.start_wipe)

        self.layout.addWidget(self.wipe_btn)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)

        self.layout.addWidget(self.progress_bar)

        self.log_table = QTableWidget()

        self.log_table.setColumnCount(7)

        self.log_table.setHorizontalHeaderLabels([
            "Device",
            "Method",
            "Status",
            "SSD Vendor",
            "Drive Type",
            "Timestamp",
            "Signature"
        ])

        self.log_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        self.layout.addWidget(self.log_table)

        self.load_logs()

        self.view_cert_btn = QPushButton("View Latest Certificate")
        self.view_cert_btn.clicked.connect(self.view_certificate)

        self.layout.addWidget(self.view_cert_btn)

        QTimer.singleShot(100, self.detect_disks)

        self.device_combo.currentIndexChanged.connect(self.update_preview)

        self.disks_info = []


    # ---------------- Disk Detection ----------------

    def detect_disks(self):

        self.disk_worker = DiskDetectWorker()
        self.disk_worker.disks_detected.connect(self.populate_disks)
        self.disk_worker.start()


    def populate_disks(self, disks):

        self.device_combo.clear()

        self.disks_info = disks

        for d in disks:

            display = f"{d.get('mount') or d.get('name')} [{d.get('disk_type')}, {d.get('vendor')}]"

            self.device_combo.addItem(display, d)

        self.update_preview()


    # ---------------- Folder Selection ----------------

    def select_folder(self):

        folder = QFileDialog.getExistingDirectory(self, "Select Folder to Wipe")

        if folder:

            folder_dict = {
                "name": folder,
                "mount": folder,
                "vendor": "N/A",
                "disk_type": "Folder",
                "size": "Unknown",
                "type": "folder"
            }

            self.disks_info.append(folder_dict)

            self.device_combo.addItem(f"{folder} [Folder]", folder_dict)

            self.device_combo.setCurrentIndex(self.device_combo.count() - 1)

            self.update_preview()


    # ---------------- Preview ----------------

    def update_preview(self):

        device = self.device_combo.currentData()

        if not device:

            self.preview_label.setText("Preview: N/A")
            return

        if device.get('type') == 'folder':

            try:

                total_files = sum(len(files) for _, _, files in os.walk(device['name']))

                total_size = sum(
                    os.path.getsize(os.path.join(root, f))
                    for root, _, files in os.walk(device['name'])
                    for f in files
                )

                self.preview_label.setText(
                    f"Total Files: {total_files}, Size: {total_size/(1024**2):.2f} MB"
                )

            except Exception as e:

                self.preview_label.setText(f"Preview Error: {e}")

        else:

            self.preview_label.setText(
                f"Device Selected: {device.get('mount') or device.get('name')}"
            )


    # ---------------- Start Wipe ----------------

    def start_wipe(self):

        device = self.device_combo.currentData()

        if not device:

            QMessageBox.warning(self, "Error", "No device selected.")
            return

        mode = "normal" if self.mode_combo.currentIndex() == 0 else "advanced"

        reply = QMessageBox.question(
            self,
            "Confirm Wipe",
            f"Are you sure you want to wipe:\n{device.get('mount') or device.get('name')}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply != QMessageBox.StandardButton.Yes:
            return

        self.progress_bar.setValue(0)
        self.wipe_btn.setEnabled(False)

        passes = self.passes_spin.value()

        self.worker = WipeWorker(device, passes=passes, mode=mode)

        self.worker.progress_update.connect(self.progress_bar.setValue)
        self.worker.wipe_finished.connect(self.wipe_finished)

        self.worker.start()


    # ---------------- Wipe Finished ----------------

    def wipe_finished(self, success, device_dict, mode):

        self.progress_bar.setValue(100)
        self.wipe_btn.setEnabled(True)

        device_info = {
            "device_path": device_dict.get("mount") or device_dict.get("name"),
            "wipe_method": "NIST SP 800-88" if mode == "normal" else "Advanced Secure Erase",
            "status": "Success" if success else "Failure",
            "os": get_os(),
            "tool_version": "SIH2K25 v1.0",
            "ssd_vendor": device_dict.get("vendor", "Unknown"),
            "disk_type": device_dict.get("disk_type", "Unknown"),
            "passes": self.passes_spin.value()
        }

        generate_certificate(device_info)

        QMessageBox.information(
            self,
            "Wipe Finished",
            "Wipe Completed Successfully!" if success else "Wipe Failed"
        )

        self.load_logs()

        self.progress_bar.setValue(0)

        self.detect_disks()


    # ---------------- Load Logs ----------------

    def load_logs(self):

        self.log_table.setRowCount(0)

        certs_folder = os.path.join(PROJECT_ROOT, "certs")

        if not os.path.exists(certs_folder):
            return

        files = sorted(
            [f for f in os.listdir(certs_folder) if f.endswith(".json")]
        )

        for f in files:

            json_path = os.path.join(certs_folder, f)

            try:

                with open(json_path, "r") as jf:
                    data = json.load(jf)

            except:
                data = {}

            row = self.log_table.rowCount()
            self.log_table.insertRow(row)

            log = data.get("log_data", {})

            self.log_table.setItem(row, 0, QTableWidgetItem(log.get("device_path", "")))
            self.log_table.setItem(row, 1, QTableWidgetItem(log.get("wipe_method", "")))
            self.log_table.setItem(row, 2, QTableWidgetItem(log.get("status", "")))
            self.log_table.setItem(row, 3, QTableWidgetItem(log.get("ssd_vendor", "")))
            self.log_table.setItem(row, 4, QTableWidgetItem(log.get("disk_type", "")))

            timestamp = f.replace("wipe_cert_", "").replace(".json", "")
            self.log_table.setItem(row, 5, QTableWidgetItem(timestamp))

            signed = _certificate_signed(json_path, certs_folder)

            symbol = "✔" if signed else "✖"

            item = QTableWidgetItem(symbol)

            color = QColor("green") if signed else QColor("red")

            item.setForeground(QBrush(color))

            font = QFont()
            font.setBold(True)
            item.setFont(font)

            item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

            self.log_table.setItem(row, 6, item)


    # ---------------- View Certificate ----------------

    def view_certificate(self):

        certs_folder = os.path.join(PROJECT_ROOT, "certs")

        if not os.path.exists(certs_folder):

            QMessageBox.information(self, "Error", "Certificates folder not found.")
            return

        pdfs = sorted(
            [f for f in os.listdir(certs_folder) if f.endswith(".pdf")]
        )

        if not pdfs:

            QMessageBox.information(self, "Info", "No certificates found.")
            return

        latest_pdf = os.path.join(certs_folder, pdfs[-1])

        if sys.platform == "win32":
            os.startfile(latest_pdf)

        elif sys.platform.startswith("linux"):
            subprocess.run(["xdg-open", latest_pdf])

        elif sys.platform == "darwin":
            subprocess.run(["open", latest_pdf])


# ---------------- Main ----------------

if __name__ == "__main__":

    if sys.platform == 'win32' and not is_admin():

        try:

            ctypes.windll.shell32.ShellExecuteW(
                None,
                "runas",
                sys.executable,
                __file__,
                None,
                1
            )

        except Exception as e:

            QMessageBox.critical(
                None,
                "Admin Access Required",
                f"Administrator privileges required.\n{e}"
            )

        sys.exit()

    app = QApplication(sys.argv)

    gui = WipeGUI()
    gui.show()

    sys.exit(app.exec())