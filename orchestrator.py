import time
from pathlib import Path
from datetime import datetime
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class BronzeTierHandler(FileSystemEventHandler):
    def __init__(self, vault_path):
        self.vault = Path(vault_path)
        self.inbox = self.vault / "Inbox"
        self.needs_action = self.vault / "Needs_Action"
        self.plans = self.vault / "Plans"
        self.logs = self.vault / "Logs"

        # Ensure folders exist
        for folder in [self.needs_action, self.plans, self.logs]:
            folder.mkdir(exist_ok=True)

    def log_action(self, message):
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        log_file = self.logs / f"bronze_tier_{datetime.now().strftime('%Y-%m-%d')}.log"
        with open(log_file, "a") as f:
            f.write(log_entry)
        print(f"✅ {message}")

    def on_created(self, event):
        if event.is_directory:
            return

        source = Path(event.src_path)

        # Step 1: Inbox → Needs_Action
        if source.parent.name == "Inbox":
            dest = self.needs_action / f"TASK_{source.name}"
            time.sleep(0.5)  # Wait for file write to complete
            try:
                source.rename(dest)
                self.log_action(f"Moved to Needs_Action: {dest.name}")
            except Exception as e:
                self.log_action(f"Error moving {source.name}: {e}")

    def process_needs_action(self):
        """Process files in Needs_Action and create plans"""
        for file in self.needs_action.glob("*"):
            if file.is_file():
                try:
                    # Read the task file
                    content = file.read_text(encoding='utf-8')

                    # Create a plan file
                    plan_name = f"PLAN_{file.stem}_{datetime.now().strftime('%H%M%S')}.md"
                    plan_path = self.plans / plan_name

                    plan_content = f"""---
title: Plan for {file.name}
status: created
date: {datetime.now().strftime('%Y-%m-%d %H:%M')}
---

# Plan: {file.stem}

## Original Request
{content}

## Proposed Actions
1. Review request details
2. Identify required steps
3. Execute approved actions
4. Log completion

## Status
- Created: {datetime.now().strftime('%Y-%m-%d %H:%M')}
- Next: Awaiting review and execution

---
Source: {file.name}
"""

                    plan_path.write_text(plan_content, encoding='utf-8')
                    self.log_action(f"Created plan: {plan_name}")

                    # Move original to Pending Approval
                    pending_path = self.vault / "pending_approval" / file.name
                    file.rename(pending_path)
                    self.log_action(f"Moved to pending approval: {file.name}")

                except Exception as e:
                    self.log_action(f"Error processing {file.name}: {e}")

def main():
    vault_path = Path(__file__).parent
    handler = BronzeTierHandler(vault_path)

    # Set up file system observer
    observer = Observer()
    observer.schedule(handler, str(vault_path / "Inbox"), recursive=False)
    observer.start()

    print("🚀 Bronze Tier Automation Started")
    print("📥 Watching: Inbox → Needs_Action → Plans")
    print("📝 Logs: /Logs folder")
    print("\nPress Ctrl+C to stop\n")

    try:
        while True:
            # Process existing files in Needs_Action every 10 seconds
            handler.process_needs_action()
            time.sleep(10)
    except KeyboardInterrupt:
        observer.stop()
        print("\n✋ Bronze Tier Automation Stopped")

    observer.join()

if __name__ == "__main__":
    main()
