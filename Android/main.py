import os
import json
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.spinner import Spinner
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout

# Import core wiping logic
from core.wipe_tool import secure_wipe
from core.advanced_wipe import advanced_secure_wipe
from certs.wipe_cert import generate_certificate

class WipeApp(App):
    def build(self):
        self.title = "SIH2K25 Secure Wipe (Android)"
        self.root_layout = BoxLayout(orientation="vertical", padding=10, spacing=10)

        # Title
        self.root_layout.add_widget(Label(text="SIH2K25 Secure Wipe Tool", font_size=22,
                                          color=(0, 0, 0, 1), size_hint=(1, 0.1)))

        # Main menu buttons
        btn_layout = BoxLayout(orientation="vertical", spacing=10, size_hint=(1, 0.5))
        btn_layout.add_widget(Button(text="Secure File Wipe", background_color=(0.2, 0.6, 1, 1),
                                     on_press=self.choose_file))
        btn_layout.add_widget(Button(text="Secure Folder Wipe", background_color=(0.2, 0.8, 0.2, 1),
                                     on_press=self.choose_folder))
        btn_layout.add_widget(Button(text="Wipe Internal Folder", background_color=(1, 0.6, 0.2, 1),
                                     on_press=self.choose_internal_folder))
        btn_layout.add_widget(Button(text="Factory Reset (Admin)", background_color=(1, 0.4, 0.4, 1),
                                     on_press=self.reset_device))
        btn_layout.add_widget(Button(text="View Certificates & Logs", background_color=(1, 0.7, 0.2, 1),
                                     on_press=self.show_logs))
        self.root_layout.add_widget(btn_layout)

        # Progress bar
        self.progress_label = Label(text="Progress: Idle", color=(0, 0, 0, 1), size_hint=(1, 0.1))
        self.progress_bar = ProgressBar(value=0, max=100, size_hint=(1, 0.1))
        self.root_layout.add_widget(self.progress_label)
        self.root_layout.add_widget(self.progress_bar)

        return self.root_layout

    # ---------------- File Chooser ----------------
    def choose_file(self, instance):
        self.file_chooser_popup("Select File to Wipe", selection_type="file")

    def choose_folder(self, instance):
        self.file_chooser_popup("Select Folder to Wipe", selection_type="folder")

    def choose_internal_folder(self, instance):
        self.file_chooser_popup("Select Folder for Internal Wipe", selection_type="folder")

    def file_chooser_popup(self, title, selection_type):
        content = BoxLayout(orientation="vertical")
        chooser = FileChooserListView(path="/sdcard", filters=[])  # Android-safe fix
        chooser.multiselect = False
        content.add_widget(chooser)

        def confirm_selection(_):
            if chooser.selection:
                target = chooser.selection[0]
                self.start_wipe(target, selection_type)
            popup.dismiss()

        btns = BoxLayout(size_hint=(1, 0.2))
        btns.add_widget(Button(text="Cancel", on_press=lambda x: popup.dismiss()))
        btns.add_widget(Button(text="Select", on_press=confirm_selection))
        content.add_widget(btns)

        popup = Popup(title=title, content=content, size_hint=(0.9, 0.9))
        popup.open()

    # ---------------- Wipe Execution ----------------
    def start_wipe(self, target, target_type):
        self.progress_label.text = f"Wiping {target}..."
        self.progress_bar.value = 0

        method_popup_layout = BoxLayout(orientation="vertical")
        spinner = Spinner(text="Normal Wipe", values=["Normal Wipe", "Advanced Secure Erase"], size_hint=(1, 0.2))
        method_popup_layout.add_widget(spinner)

        def do_wipe(_):
            method = spinner.text
            success = False
            try:
                if method == "Normal Wipe":
                    success = secure_wipe({"name": target, "type": target_type}, passes=1)
                else:
                    success = advanced_secure_wipe({"name": target, "type": target_type}, passes=3)
            except Exception as e:
                print("[ERROR]", e)
                success = False

            status = "Success" if success else "Failure"

            device_info = {
                "device_path": target,
                "wipe_method": method,
                "status": status,
                "tool_version": "SIH2K25-Android v1.0"
            }

            generate_certificate(device_info)
            self.progress_label.text = f"Wipe {status}"
            self.progress_bar.value = 100
            popup.dismiss()

        btns = BoxLayout(size_hint=(1, 0.2))
        btns.add_widget(Button(text="Cancel", on_press=lambda x: popup.dismiss()))
        btns.add_widget(Button(text="Start", on_press=do_wipe))
        method_popup_layout.add_widget(btns)

        popup = Popup(title="Select Wipe Method", content=method_popup_layout, size_hint=(0.8, 0.5))
        popup.open()

    # ---------------- Reset Device ----------------
    def reset_device(self, instance):
        popup = Popup(title="Factory Reset",
                      content=Label(text="⚠ Full device reset requires Admin/root permissions.\n"
                                         "For demo, this only shows awareness."),
                      size_hint=(0.8, 0.4))
        popup.open()

    # ---------------- Show Logs ----------------
    def show_logs(self, instance):
        certs_folder = os.path.join(os.path.dirname(__file__), "..", "certs")
        layout = GridLayout(cols=3, spacing=5, size_hint_y=None)
        layout.bind(minimum_height=layout.setter('height'))

        if os.path.exists(certs_folder):
            files = sorted([f for f in os.listdir(certs_folder) if f.endswith(".json")])
            for f in files:
                with open(os.path.join(certs_folder, f), "r") as jf:
                    data = json.load(jf)
                log_data = data.get("log_data", {})
                device = log_data.get("device_path", "")
                status = log_data.get("status", "")
                sig_status = "✔" if log_data.get("digital_signature") else "✖"

                color = (0, 1, 0, 1) if sig_status == "✔" else (1, 0, 0, 1)
                layout.add_widget(Label(text=device, color=(0, 0, 0, 1)))
                layout.add_widget(Label(text=status, color=(0, 0, 0, 1)))
                layout.add_widget(Label(text=sig_status, color=color))

        scroll = ScrollView(size_hint=(1, 1))
        scroll.add_widget(layout)
        popup = Popup(title="Certificates & Logs", content=scroll, size_hint=(0.9, 0.9))
        popup.open()


if __name__ == "__main__":
    WipeApp().run()
