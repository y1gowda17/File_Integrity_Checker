
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import os
import json
import hashlib
import shutil
from datetime import datetime
import plc


# =====================================================
# CONFIGURATION
# =====================================================

BASE_DIR = plc.BASE_DIR
DB_FILE = plc.DATABASE_FILE
BACKUP_DIR = plc.BACKUP_DIR
LOG_FILE = plc.LOG_FILE
REPORT_FILE = plc.REPORT_FILE

BG = "#101827"
PANEL = "#1b293b"
ACCENT = "#38bdf8"
GREEN = "#22c55e"
RED = "#ef4444"
ORANGE = "#f59e0b"
WHITE = "#f1f5f9"

monitoring = False


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def read_database():
    if not os.path.exists(DB_FILE):
        return {}

    try:
        with open(DB_FILE, "r") as f:
            data = json.load(f)
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def write_database(data):
    os.makedirs(os.path.dirname(DB_FILE), exist_ok=True)

    temp_file = DB_FILE + ".tmp"

    with open(temp_file, "w") as f:
        json.dump(data, f, indent=4)

    os.replace(temp_file, DB_FILE)


def file_hash(path):
    sha = hashlib.sha256()

    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            sha.update(chunk)

    return sha.hexdigest()


def backup_path(filename):
    return os.path.join(BACKUP_DIR, filename)


def get_status(filename, database):
    path = os.path.join(BASE_DIR, filename)

    if not os.path.isfile(path):
        return "MISSING"

    trusted_hash = database.get(filename)

    if not trusted_hash:
        return "NO BASELINE"

    if file_hash(path) == trusted_hash:
        return "SAFE"

    return "MODIFIED"


def verified_backup(filename, trusted_hash):
    path = backup_path(filename)

    if not os.path.isfile(path):
        return False

    try:
        return file_hash(path) == trusted_hash
    except Exception:
        return False


def log(message):
    plc.write_log(message)
    refresh_logs()


# =====================================================
# MAIN WINDOW
# =====================================================

root = tk.Tk()
root.title("Python File Integrity Checker")
root.geometry("1400x850")
root.state("zoomed")
root.configure(bg=BG)

style = ttk.Style()
style.theme_use("clam")

style.configure(
    "Treeview",
    background=PANEL,
    foreground=WHITE,
    fieldbackground=PANEL,
    rowheight=25,
    font=("Arial", 9)
)

style.configure(
    "Treeview.Heading",
    background="#26374d",
    foreground=WHITE,
    font=("Arial", 9, "bold")
)

style.map(
    "Treeview",
    background=[("selected", "#075985")]
)


# =====================================================
# HEADER
# =====================================================

header = tk.Frame(root, bg=BG)
header.pack(fill="x", padx=20, pady=(10, 5))

tk.Label(
    header,
    text="FILE INTEGRITY CHECKER",
    bg=BG,
    fg=ACCENT,
    font=("Arial", 21, "bold")
).pack(anchor="w")

tk.Label(
    header,
    text="Security Monitoring | SHA-256 | Backup & Recovery",
    bg=BG,
    fg="#94a3b8",
    font=("Arial", 10)
).pack(anchor="w")


# =====================================================
# STATUS CARDS
# =====================================================

cards = tk.Frame(root, bg=BG)
cards.pack(fill="x", padx=18, pady=5)

card_values = {}


def create_card(title, color):
    frame = tk.Frame(cards, bg=PANEL, padx=10, pady=7)
    frame.pack(side="left", expand=True, fill="x", padx=4)

    tk.Label(
        frame,
        text=title,
        bg=PANEL,
        fg="#94a3b8",
        font=("Arial", 9, "bold")
    ).pack()

    value = tk.Label(
        frame,
        text="0",
        bg=PANEL,
        fg=color,
        font=("Arial", 21, "bold")
    )
    value.pack(pady=2)

    card_values[title] = value


create_card("SAFE", GREEN)
create_card("MODIFIED", RED)
create_card("MISSING", ORANGE)
create_card("MONITORED", ACCENT)


# =====================================================
# BUTTON PANEL - MOVED ABOVE TABLE AND LOGS
# =====================================================

button_panel = tk.Frame(root, bg=BG)
button_panel.pack(fill="x", padx=18, pady=6)


def make_button(text, command, color):
    return tk.Button(
        button_panel,
        text=text,
        command=command,
        bg=color,
        fg="#07111f",
        activebackground=WHITE,
        activeforeground="#07111f",
        font=("Arial", 9, "bold"),
        relief="flat",
        padx=8,
        pady=9,
        cursor="hand2"
    )


# Buttons are arranged in two rows.
# All buttons remain above the expandable table.

button_definitions = [
    ("CHECK INTEGRITY", "check"),
    ("SAVE BASELINE", "baseline"),
    ("CREATE BACKUPS", "create"),
    ("VERIFY BACKUPS", "verify"),
    ("RESTORE FILES", "restore"),
    ("AUTHORISE CHANGES", "authorise"),
    ("START MONITORING", "start"),
    ("STOP MONITORING", "stop"),
    ("VIEW REPORT", "report")
]

button_commands = {}


def build_buttons():
    for index, (name, key) in enumerate(button_definitions):
        row = index // 5
        column = index % 5

        colors = {
            "check": ACCENT,
            "baseline": GREEN,
            "create": ACCENT,
            "verify": ACCENT,
            "restore": ORANGE,
            "authorise": ORANGE,
            "start": GREEN,
            "stop": RED,
            "report": ACCENT
        }

        button = make_button(
            name,
            lambda k=key: button_commands[k](),
            colors[key]
        )

        button.grid(
            row=row,
            column=column,
            padx=4,
            pady=4,
            sticky="ew"
        )

    for column in range(5):
        button_panel.grid_columnconfigure(column, weight=1)


# =====================================================
# MONITORED FILES TABLE
# =====================================================

main_panel = tk.Frame(
    root,
    bg=PANEL,
    padx=12,
    pady=8
)

main_panel.pack(
    fill="both",
    expand=True,
    padx=20,
    pady=5
)

tk.Label(
    main_panel,
    text="MONITORED FILES",
    bg=PANEL,
    fg=ACCENT,
    font=("Arial", 11, "bold")
).pack(anchor="w", pady=(0, 6))

columns = ("filename", "status", "current_hash")

tree = ttk.Treeview(
    main_panel,
    columns=columns,
    show="headings",
    height=5
)

tree.heading("filename", text="FILE NAME")
tree.heading("status", text="INTEGRITY STATUS")
tree.heading("current_hash", text="CURRENT SHA-256 HASH")

tree.column("filename", width=220)
tree.column("status", width=180)
tree.column("current_hash", width=650)

tree.pack(fill="both", expand=True)


# =====================================================
# SECURITY LOGS
# =====================================================

log_panel = tk.Frame(
    root,
    bg=PANEL,
    padx=12,
    pady=7
)

log_panel.pack(fill="x", padx=20, pady=5)

tk.Label(
    log_panel,
    text="RECENT SECURITY LOGS",
    bg=PANEL,
    fg=ACCENT,
    font=("Arial", 10, "bold")
).pack(anchor="w")

log_box = tk.Text(
    log_panel,
    height=4,
    bg="#0b1220",
    fg="#cbd5e1",
    insertbackground=WHITE,
    font=("Consolas", 9),
    relief="flat"
)

log_box.pack(fill="x", pady=5)


def refresh_logs():
    log_box.delete("1.0", tk.END)

    if not os.path.exists(LOG_FILE):
        log_box.insert(tk.END, "No security logs available.")
        return

    try:
        with open(LOG_FILE, "r") as f:
            lines = f.readlines()

        log_box.insert(tk.END, "".join(lines[-10:]))
        log_box.see(tk.END)

    except Exception as e:
        log_box.insert(tk.END, str(e))


# =====================================================
# REFRESH DASHBOARD
# =====================================================

def refresh_dashboard():
    database = read_database()

    for item in tree.get_children():
        tree.delete(item)

    counts = {
        "SAFE": 0,
        "MODIFIED": 0,
        "MISSING": 0,
        "NO BASELINE": 0
    }

    for filename in plc.FILES:
        path = os.path.join(BASE_DIR, filename)

        status = get_status(filename, database)
        counts[status] += 1

        current = (
            file_hash(path)
            if os.path.isfile(path)
            else "Unavailable"
        )

        tree.insert(
            "",
            tk.END,
            values=(filename, status, current)
        )

    card_values["SAFE"].config(text=str(counts["SAFE"]))
    card_values["MODIFIED"].config(text=str(counts["MODIFIED"]))
    card_values["MISSING"].config(text=str(counts["MISSING"]))
    card_values["MONITORED"].config(text=str(len(plc.FILES)))

    refresh_logs()


# =====================================================
# CHECK INTEGRITY
# =====================================================

def check_integrity():
    database = read_database()

    safe = []
    modified = []
    missing = []

    for filename in plc.FILES:
        status = get_status(filename, database)

        if status == "SAFE":
            safe.append(filename)
        elif status == "MODIFIED":
            modified.append(filename)
        elif status == "MISSING":
            missing.append(filename)

    report = [
        "FILE INTEGRITY CHECKER REPORT",
        "Generated: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "=" * 50,
        "SAFE FILES: " + str(safe),
        "MODIFIED FILES: " + str(modified),
        "MISSING FILES: " + str(missing)
    ]

    os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)

    with open(REPORT_FILE, "w") as f:
        f.write("\n".join(report))

    refresh_dashboard()

    log("Manual integrity check completed.")

    messagebox.showinfo(
        "Integrity Check",
        f"Safe: {len(safe)}\n"
        f"Modified: {len(modified)}\n"
        f"Missing: {len(missing)}\n\n"
        "Integrity report generated."
    )


# =====================================================
# SAVE BASELINE
# =====================================================

def save_baseline():
    if not messagebox.askyesno(
        "Confirm Baseline",
        "This will replace the trusted hashes of the monitored files.\n"
        "Continue only if the current files are trusted.\n\nContinue?"
    ):
        return

    database = {}

    for filename in plc.FILES:
        path = os.path.join(BASE_DIR, filename)

        if os.path.isfile(path):
            database[filename] = file_hash(path)

    write_database(database)

    log("New trusted baseline saved.")

    refresh_dashboard()

    messagebox.showinfo(
        "Success",
        "Trusted baseline saved successfully."
    )


# =====================================================
# CREATE BACKUPS
# =====================================================

def create_backups():
    database = read_database()

    if not database:
        messagebox.showwarning(
            "No Baseline",
            "Save a trusted baseline first."
        )
        return

    os.makedirs(BACKUP_DIR, exist_ok=True)

    created = 0

    for filename, trusted_hash in database.items():
        source = os.path.join(BASE_DIR, filename)

        if not os.path.isfile(source):
            continue

        if file_hash(source) != trusted_hash:
            continue

        destination = backup_path(filename)

        shutil.copy2(source, destination)

        if file_hash(destination) == trusted_hash:
            created += 1

    log(f"Created or verified {created} trusted backups.")

    messagebox.showinfo(
        "Backup",
        f"Successfully created and verified {created} backups."
    )


# =====================================================
# VERIFY BACKUPS
# =====================================================

def verify_backups():
    database = read_database()

    good = 0
    bad = 0

    for filename, trusted_hash in database.items():
        if verified_backup(filename, trusted_hash):
            good += 1
        else:
            bad += 1

    log(
        f"Backup verification: {good} valid, "
        f"{bad} invalid or missing."
    )

    messagebox.showinfo(
        "Backup Verification",
        f"Valid backups: {good}\n"
        f"Invalid or missing: {bad}"
    )


# =====================================================
# RESTORE FILES
# =====================================================

def restore_files():
    database = read_database()

    if not messagebox.askyesno(
        "Confirm Restoration",
        "Restore modified or missing files from verified backups?"
    ):
        return

    restored = []
    failed = []

    for filename in plc.FILES:
        status = get_status(filename, database)

        if status not in ("MODIFIED", "MISSING"):
            continue

        trusted_hash = database.get(filename)

        if not trusted_hash:
            failed.append(filename)
            continue

        if not verified_backup(filename, trusted_hash):
            failed.append(filename)
            continue

        source = backup_path(filename)
        destination = os.path.join(BASE_DIR, filename)

        try:
            shutil.copy2(source, destination)

            if file_hash(destination) == trusted_hash:
                restored.append(filename)
            else:
                failed.append(filename)

        except Exception:
            failed.append(filename)

    log(
        f"Manual restoration: {len(restored)} restored, "
        f"{len(failed)} failed."
    )

    refresh_dashboard()

    messagebox.showinfo(
        "Restoration Result",
        f"Restored: {restored}\n\nCould not restore: {failed}"
    )


# =====================================================
# ADMINISTRATOR LOGIN
# =====================================================

def admin_login():
    username = simpledialog.askstring(
        "Administrator Login",
        "Enter username:",
        parent=root
    )

    if username is None:
        return False

    password = simpledialog.askstring(
        "Administrator Login",
        "Enter password:",
        show="*",
        parent=root
    )

    if password is None:
        return False

    digest = hashlib.sha256(password.encode()).hexdigest()

    if (
        username == plc.ADMIN_USERNAME
        and digest == plc.ADMIN_PASSWORD_HASH
    ):
        log("Administrator login successful.")
        return True

    log("Failed administrator login attempt.")

    messagebox.showerror(
        "Login Failed",
        "Invalid username or password."
    )

    return False


# =====================================================
# AUTHORISED FILE CHANGES
# =====================================================

def authorize_changes():
    if not admin_login():
        return

    database = read_database()

    available = [
        filename for filename in plc.FILES
        if os.path.isfile(os.path.join(BASE_DIR, filename))
    ]

    if not available:
        messagebox.showwarning(
            "No Files",
            "No registered monitored files currently exist."
        )
        return

    selected = simpledialog.askstring(
        "Select File",
        "Enter the exact file name to authorise:\n\n"
        + "\n".join(available),
        parent=root
    )

    if selected is None:
        return

    selected = selected.strip()

    if selected not in available:
        messagebox.showerror(
            "Invalid File",
            "Select a file from the displayed registered files."
        )
        return

    if not messagebox.askyesno(
        "Authorise Modification",
        f"Approve the current contents of {selected} as the new baseline?"
    ):
        return

    source = os.path.join(BASE_DIR, selected)
    new_hash = file_hash(source)

    os.makedirs(BACKUP_DIR, exist_ok=True)

    destination = backup_path(selected)

    try:
        shutil.copy2(source, destination)

        if file_hash(destination) != new_hash:
            raise Exception("Backup verification failed.")

        database[selected] = new_hash

        write_database(database)

        log(f"Administrator authorised changes to {selected}.")

        refresh_dashboard()

        messagebox.showinfo(
            "Authorisation Successful",
            f"{selected} has been authorised.\n"
            "Its new baseline and backup have been saved."
        )

    except Exception as e:
        messagebox.showerror("Error", str(e))


# =====================================================
# AUTOMATIC MONITORING
# =====================================================

def monitor_cycle():
    global monitoring

    if not monitoring:
        return

    database = read_database()

    for filename in plc.FILES:
        status = get_status(filename, database)

        if status not in ("MODIFIED", "MISSING"):
            continue

        trusted_hash = database.get(filename)

        if trusted_hash and verified_backup(filename, trusted_hash):
            try:
                destination = os.path.join(BASE_DIR, filename)

                shutil.copy2(
                    backup_path(filename),
                    destination
                )

                if file_hash(destination) == trusted_hash:
                    log(f"Automatic recovery successful: {filename}")
                else:
                    log(f"Automatic recovery verification failed: {filename}")

            except Exception as e:
                log(f"Automatic recovery failed for {filename}: {e}")

        else:
            log(
                f"ALERT: {filename} is {status}. "
                "No verified backup available."
            )

    refresh_dashboard()

    if monitoring:
        root.after(5000, monitor_cycle)


def start_monitoring():
    global monitoring

    if monitoring:
        return

    monitoring = True

    log("Automatic monitoring started.")

    monitor_cycle()


def stop_monitoring():
    global monitoring

    if not monitoring:
        return

    monitoring = False

    log("Automatic monitoring stopped.")

    refresh_dashboard()


# =====================================================
# VIEW INTEGRITY REPORT
# =====================================================

def view_report():
    if not os.path.exists(REPORT_FILE):
        messagebox.showwarning(
            "Report",
            "No report exists. Run an integrity check first."
        )
        return

    window = tk.Toplevel(root)
    window.title("Integrity Report")
    window.geometry("650x450")
    window.configure(bg=BG)

    box = tk.Text(
        window,
        bg="#0b1220",
        fg=WHITE,
        font=("Consolas", 10)
    )

    box.pack(fill="both", expand=True, padx=10, pady=10)

    with open(REPORT_FILE, "r") as f:
        box.insert(tk.END, f.read())

    box.config(state="disabled")


# =====================================================
# CONNECT BUTTONS TO FUNCTIONS
# =====================================================

button_commands.update({
    "check": check_integrity,
    "baseline": save_baseline,
    "create": create_backups,
    "verify": verify_backups,
    "restore": restore_files,
    "authorise": authorize_changes,
    "start": start_monitoring,
    "stop": stop_monitoring,
    "report": view_report
})


# =====================================================
# START APPLICATION
# =====================================================

build_buttons()
refresh_dashboard()

def close_application():
    global monitoring
    monitoring = False
    root.destroy()


root.protocol("WM_DELETE_WINDOW", close_application)

root.mainloop()
   