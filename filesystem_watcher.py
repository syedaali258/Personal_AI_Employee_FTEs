import time
from pathlib import Path
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class DropHandler(FileSystemEventHandler):
    def __init__(self, vault_path):
        self.needs_action = Path(vault_path) / "Needs_Action"
        self.needs_action.mkdir(exist_ok=True)
    
    def on_created(self, event):
        if event.is_directory:
            return
        source = Path(event.src_path)
        if source.parent.name == "Inbox":
            dest = self.needs_action / f"FILE_{source.name}"
            source.rename(dest)
            print(f"✅ Moved to Needs_Action: {dest.name}")

vault_path = Path(__file__).parent
observer = Observer()
observer.schedule(DropHandler(vault_path), str(vault_path / "Inbox"), recursive=False)
observer.start()
print("🚀 File System Watcher started... Drop files in /Inbox")
try:
    while True:
        time.sleep(10)
except KeyboardInterrupt:
    observer.stop()