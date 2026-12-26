"""VoiceDrive Assistant Python/Kivy port. Real Kali runtime and speech bridge are not included yet."""
import os, hashlib, threading, platform
from pathlib import Path
from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.utils import platform as kivy_platform

KV = """
<RootUI>:
    orientation: 'vertical'
    padding: dp(12)
    spacing: dp(8)
    canvas.before:
        Color:
            rgba: .035, .055, .10, 1
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: '[b]VOICEDRIVE ASSISTANT[/b]  [color=45D6C5]PYTHON EDITION[/color]'
        markup: True
        size_hint_y: None
        height: dp(48)
        font_size: '18sp'
    BoxLayout:
        size_hint_y: None
        height: dp(46)
        spacing: dp(5)
        Button:
            text: 'Storage'
            on_release: root.show_tab('storage')
        Button:
            text: 'Duplicates'
            on_release: root.show_tab('duplicates')
        Button:
            text: 'Assistant'
            on_release: root.show_tab('assistant')
        Button:
            text: 'Linux'
            on_release: root.show_tab('linux')
    ScrollView:
        do_scroll_x: False
        GridLayout:
            id: body
            cols: 1
            spacing: dp(8)
            padding: dp(4)
            size_hint_y: None
            height: self.minimum_height
    Label:
        text: root.status
        size_hint_y: None
        height: dp(30)
        color: .55,.83,.80,1
        font_size: '11sp'
"""

class RootUI(BoxLayout):
    status = StringProperty("Ready")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        Clock.schedule_once(lambda *_: self.show_tab("storage"), 0)

    def clear(self):
        self.ids.body.clear_widgets()

    def label(self, text, height=dp(54), color=(.88,.93,1,1)):
        w = Label(text=text, markup=True, size_hint_y=None, height=height,
                  halign="left", valign="middle", color=color, font_size="14sp")
        w.bind(width=lambda obj, val: setattr(obj, "text_size", (val, None)))
        self.ids.body.add_widget(w)
        return w

    def button(self, title, callback):
        b = Button(text=title, size_hint_y=None, height=dp(46))
        b.bind(on_release=lambda *_: callback())
        self.ids.body.add_widget(b)

    def show_tab(self, tab):
        self.clear()
        if tab == "storage":
            self.label("[b]DEVICE STORAGE[/b]", dp(40))
            self.label("फोन की shared storage का विवरण Android API से पढ़ा जाता है।")
            self.button("Refresh storage", self.storage_info)
            self.button("Scan accessible files", self.scan_files)
            self.storage_info()
        elif tab == "duplicates":
            self.label("[b]DUPLICATE FINDER[/b]", dp(40))
            self.label("SHA-256 hash से समान फाइलें खोजें। पहले Storage tab से scan करना जरूरी नहीं।")
            self.button("Scan duplicates", self.scan_duplicates)
            self.label("हर फाइल हटाने से पहले पुष्टि ली जाएगी।", dp(42), (1,.78,.4,1))
        elif tab == "assistant":
            self.label("[b]VOICE ASSISTANT[/b]", dp(40))
            self.label("यह शुरुआती Python build text commands लेता है। Speech recognition और Hindi TTS native bridge अभी बाकी हैं।")
            from kivy.uix.textinput import TextInput
            field = TextInput(hint_text="storage / duplicate / kali", multiline=False,
                              size_hint_y=None, height=dp(48))
            self.ids.body.add_widget(field)
            output = self.label("", dp(65))
            self.button("Run command", lambda: setattr(output, "text", self.reply(field.text)))
        else:
            self.label("[b]LINUX ENVIRONMENT[/b]", dp(40))
            self.label("[color=FFC766]असली Kali Linux runtime अभी शामिल नहीं है।[/color]")
            self.label("यह पेज केवल Python/Android environment की जानकारी दिखाता है।")
            self.button("Show environment", lambda: self.label(
                f"OS: {platform.platform()}\nPython: {platform.python_version()}\nMachine: {platform.machine()}", dp(80)))
            self.label("Kali NetHunter rootless/proot को अलग से integrate और device पर test करना होगा।", dp(70))

    def root_path(self):
        return "/storage/emulated/0" if kivy_platform == "android" else str(Path.home())

    def has_access(self):
        if kivy_platform != "android":
            return True
        try:
            from jnius import autoclass
            Env = autoclass("android.os.Environment")
            if Env.isExternalStorageManager():
                return True
            Activity = autoclass("org.kivy.android.PythonActivity").mActivity
            Intent = autoclass("android.content.Intent")
            Uri = autoclass("android.net.Uri")
            intent = Intent("android.settings.MANAGE_APP_ALL_FILES_ACCESS_PERMISSION")
            intent.setData(Uri.parse("package:" + Activity.getPackageName()))
            Activity.startActivity(intent)
            self.status = "Settings में VoiceDrive को file access दें और वापस आएँ"
        except Exception as exc:
            self.status = "Permission error: " + str(exc)
        return False

    def storage_info(self):
        try:
            st = os.statvfs(self.root_path())
            total, free = st.f_blocks * st.f_frsize, st.f_bavail * st.f_frsize
            self.label(f"[b]Path:[/b] {self.root_path()}\n[b]Total:[/b] {total/1024**3:.2f} GB\n[b]Free:[/b] {free/1024**3:.2f} GB\n[b]Used:[/b] {(total-free)/1024**3:.2f} GB", dp(105))
            self.status = "Storage refreshed"
        except Exception as exc:
            self.label("Storage unavailable: " + str(exc), dp(60), (1,.5,.45,1))
            self.status = "Storage access failed"

    def scan_files(self):
        if not self.has_access():
            return
        self.status = "Scanning…"
        root = self.root_path()
        def worker():
            count = total = 0
            largest = []
            for base, dirs, files in os.walk(root):
                dirs[:] = [d for d in dirs if d not in ("Android/data", "Android/obb")]
                for name in files:
                    path = os.path.join(base, name)
                    try:
                        size = os.path.getsize(path)
                        count += 1
                        total += size
                        largest.append((size, path))
                    except OSError:
                        pass
            largest.sort(reverse=True)
            Clock.schedule_once(lambda *_: self.show_scan(count, total, largest[:10]), 0)
        threading.Thread(target=worker, daemon=True).start()

    def show_scan(self, count, total, largest):
        self.label(f"[b]Scan complete[/b]\nFiles: {count:,}   Size: {total/1024**3:.2f} GB", dp(65))
        for size, path in largest:
            self.label(f"{size/1024**2:.1f} MB  {path}", dp(45))
        self.status = f"Scanned {count} files"

    def scan_duplicates(self):
        if not self.has_access():
            return
        self.status = "Checking SHA-256…"
        root = self.root_path()
        def worker():
            seen, duplicates = {}, []
            for base, dirs, files in os.walk(root):
                dirs[:] = [d for d in dirs if d not in ("Android/data", "Android/obb")]
                for name in files:
                    path = os.path.join(base, name)
                    try:
                        size = os.path.getsize(path)
                        if not size:
                            continue
                        digest = hashlib.sha256()
                        with open(path, "rb") as stream:
                            for chunk in iter(lambda: stream.read(1024*1024), b""):
                                digest.update(chunk)
                        key = (size, digest.hexdigest())
                        if key in seen:
                            duplicates.append((path, seen[key], size))
                        else:
                            seen[key] = path
                    except OSError:
                        continue
            Clock.schedule_once(lambda *_: self.show_duplicates(duplicates), 0)
        threading.Thread(target=worker, daemon=True).start()

    def show_duplicates(self, duplicates):
        self.label(f"[b]Duplicates found: {len(duplicates)}[/b]", dp(45))
        for path, original, size in duplicates[:100]:
            self.label(f"{size/1024**2:.2f} MB\nOriginal: {original}\nDuplicate: {path}", dp(90))
            self.button("Delete duplicate (confirm)", lambda p=path: self.confirm_delete(p))
        self.status = f"Found {len(duplicates)} duplicate files"

    def confirm_delete(self, path):
        box = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        box.add_widget(Label(text="क्या इस फाइल को स्थायी रूप से हटाना है?\n" + path))
        row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        popup = Popup(title="Confirm delete", content=box, size_hint=(.9,.42))
        yes, no = Button(text="Delete"), Button(text="Cancel")
        row.add_widget(yes); row.add_widget(no); box.add_widget(row)
        yes.bind(on_release=lambda *_: (self.delete_file(path), popup.dismiss()))
        no.bind(on_release=popup.dismiss)
        popup.open()

    def delete_file(self, path):
        try:
            os.remove(path)
            self.status = "File deleted"
        except OSError as exc:
            self.status = "Delete failed: " + str(exc)

    def reply(self, command):
        command = command.lower()
        if "storage" in command:
            return "Storage tab खोलकर Refresh storage दबाएँ।"
        if "duplicate" in command:
            return "Duplicates tab में Scan duplicates दबाएँ।"
        if "kali" in command or "linux" in command:
            return "असली Kali Linux runtime अभी install नहीं है।"
        return "मैं storage, duplicate scan और Linux status commands समझता हूँ।"

class VoiceDriveApp(App):
    def build(self):
        Builder.load_string(KV)
        return RootUI()

if __name__ == "__main__":
    VoiceDriveApp().run()
