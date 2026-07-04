import sys
import os
import importlib.util
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
import threading

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))


def load_module_from_path(path, module_name):
    if not os.path.isfile(path):
        return None
    try:
        spec = importlib.util.spec_from_file_location(module_name, path)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        return module
    except Exception:
        return None


windows_module = load_module_from_path(
    os.path.join(SCRIPT_DIR, "networkCredentialsGetter-windows.py"),
    "networkCredentialsGetter_windows",
)
android_module = load_module_from_path(
    os.path.join(SCRIPT_DIR, "networkCredentialsGetter-android.py"),
    "networkCredentialsGetter_android",
)


def get_wifi_credentials_win():
    if not windows_module:
        return None, None
    if hasattr(windows_module, "get_wifi_credentials_win"):
        return windows_module.get_wifi_credentials_win()
    if hasattr(windows_module, "get_current_ssid") and hasattr(windows_module, "get_wifi_password"):
        ssid = windows_module.get_current_ssid()
        pwd = windows_module.get_wifi_password(ssid) if ssid else None
        return ssid, pwd
    return None, None


def get_wifi_credentials_android():
    if not android_module:
        return None, None
    if hasattr(android_module, "get_wifi_credentials_android"):
        return android_module.get_wifi_credentials_android()
    if hasattr(android_module, "get_wifi_credentials"):
        return android_module.get_wifi_credentials()
    return None, None

class WiFiApp(BoxLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.padding = 20
        self.spacing = 10

        self.add_widget(Label(text="WiFi Credential Extractor", font_size='20sp', bold=True))

        self.output = TextInput(multiline=True, readonly=True, size_hint_y=0.8)
        self.output.text = "Ready...\n"
        self.add_widget(self.output)

        btn = Button(text="Get SSID & Password", size_hint_y=0.2)
        btn.bind(on_press=self.start_extraction)
        self.add_widget(btn)

    def start_extraction(self, instance, *args):
        self.output.text = "Working...\n"
        #run in a separate thread to prevent the GUI from freezing
        threading.Thread(target=self.run_logic).start()

    def run_logic(self):
        result = ""
        try:
            if sys.platform == "win32":
                if get_wifi_credentials_win:
                    #your Windows function should return a string or tuple
                    ssid, pwd = get_wifi_credentials_win() 
                    result = f"Network: {ssid}\nPassword: {pwd}"
                else:
                    result = "Windows module not found."
            
            elif hasattr(sys, "getandroidapilevel"):
                if get_wifi_credentials_android:
                    ssid, pwd = get_wifi_credentials_android()
                    if ssid:
                        result = f"Network: {ssid}\nPassword: {pwd}"
                    else:
                        result = "Failed: Root access denied or not rooted."
                else:
                    result = "Android module not found."
            else:
                result = "Unsupported OS"
        except Exception as e:
            result = f"Error: {str(e)}"

        #update GUI safely on the main thread
        Clock.schedule_once(lambda dt: self.update_output(result))

    def update_output(self, text):
        self.output.text = text

class MainApp(App):
    def build(self):
        return WiFiApp()

if __name__ == "__main__":
    MainApp().run()   