import sys
import os

# Add project root to path
sys.path.append(os.path.dirname(__file__))

from gui.main_gui import WipeGUI
from PyQt6.QtWidgets import QApplication

app = QApplication(sys.argv)

window = WipeGUI()
window.show()

sys.exit(app.exec())
