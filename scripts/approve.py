#!/usr/bin/env python3
"""
Bronze Tier Approval Script
Helps review and approve tasks in Pending_Approval folder
"""

from pathlib import Path
from datetime import datetime

def main():
    vault = Path(__file__).parent.parent
    pending = vault / "Pending_Approval"
    done = vault / "Done"
    plans = vault / "Plans"
    logs = vault / "Logs"

    # Ensure folders exist
    done.mkdir(exist_ok=True)
    logs.mkdir(exist_ok=True)

    # Get all files in Pending_Approval
    pending_files = list(pending.glob("*"))

    if not pending_files:
        print("✅ No files pending approval!")
        return

    print(f"\n📋 Found {len(pending_files)} file(s) pending approval:\n")

    for file in pending_files:
        if not file.is_file():
            continue

        print("=" * 60)
        print(f"📄 File: {file.name}")
        print("=" * 60)

        # Show file content
        try:
            content = file.read_text(encoding='utf-8')
            print(f"\nContent:\n{content}\n")
        except Exception as e:
            print(f"⚠️  Could not read file: {e}\n")

        # Find associated plan
        task_name = file.stem.replace("TASK_", "")
        plan_files = list(plans.glob(f"PLAN_{task_name}*.md"))

        if plan_files:
            print(f"📝 Associated Plan: {plan_files[0].name}")
            try:
                plan_content = plan_files[0].read_text(encoding='utf-8')
                print(f"\n{plan_content}\n")
            except Exception as e:
                print(f"⚠️  Could not read plan: {e}\n")

        # Ask for approval
        print("-" * 60)
        response = input("Approve this task? (y/n/q to quit): ").strip().lower()

        if response == 'q':
            print("\n👋 Approval process stopped")
            break
        elif response == 'y':
            # Move to Done
            try:
                dest = done / file.name
                file.rename(dest)
                print(f"✅ Approved and moved to Done: {file.name}")

                # Move associated plan too
                if plan_files:
                    plan_dest = done / plan_files[0].name
                    plan_files[0].rename(plan_dest)
                    print(f"✅ Plan also moved to Done: {plan_files[0].name}")

                # Log the approval
                log_file = logs / f"approvals_{datetime.now().strftime('%Y-%m-%d')}.log"
                timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                with open(log_file, "a") as f:
                    f.write(f"[{timestamp}] APPROVED: {file.name}\n")

            except Exception as e:
                print(f"❌ Error moving file: {e}")
        else:
            print(f"⏭️  Skipped: {file.name}")

        print()

    print("\n✅ Approval process complete!")

if __name__ == "__main__":
    main()
