from datetime import datetime
import hashlib
import os
import json
import time
import shutil
import getpass
# Project directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Files to monitor
FILES = [
    "sample.txt",
    "student_records.txt",
    "college_marks.txt"
]

# Database location
DATABASE_DIR = os.path.join(BASE_DIR, "database")
DATABASE_FILE = os.path.join(DATABASE_DIR, "hash_database.json")
# Security log location
LOG_DIR = os.path.join(BASE_DIR, "logs")
LOG_FILE = os.path.join(LOG_DIR, "security_log.txt")
REPORT_FILE = os.path.join(
    LOG_DIR, "integrity_report.txt"
)
# Backup location
BACKUP_DIR = os.path.join(BASE_DIR, "backups")
# Administrator credentials
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD_HASH = "926804410ddfd73a0e5f31138fb642f43ab37433727a15063146818f0be1b84e"


def admin_login():

    print("\n===== ADMINISTRATOR LOGIN =====")

    username = input("Enter administrator username: ")
    password = getpass.getpass("Enter administrator password: ")

    # Convert entered password into SHA-256 hash
    entered_hash = hashlib.sha256(
        password.encode()
    ).hexdigest()

    # Verify username and password hash
    if username == ADMIN_USERNAME and entered_hash == ADMIN_PASSWORD_HASH:

        print("\nAdministrator login successful!")
        write_log("Administrator logged in.")

        return True

    else:

        print("\nACCESS DENIED!")
        write_log("Failed administrator login attempt.")

        return False


# Calculate SHA-256 hash
def calculate_hash(filename):

    sha256 = hashlib.sha256()

    with open(filename, "rb") as file:
        while True:
            data = file.read(4096)

            if not data:
                break

            sha256.update(data)

    return sha256.hexdigest()


# Save original hashes
def save_hashes():

    hashes = {}

    for file in FILES:

        file_path = os.path.join(BASE_DIR, file)

        if os.path.exists(file_path):
            hashes[file] = calculate_hash(file_path)
            print(file, "- Hash saved")

        else:
            print(file, "- File not found")

    os.makedirs(DATABASE_DIR, exist_ok=True)

    with open(DATABASE_FILE, "w") as database:
        json.dump(hashes, database, indent=4)

    print("\nOriginal hashes saved successfully!")

# Manual integrity check

def check_integrity():

    if not os.path.exists(DATABASE_FILE):
        print("\nHash database not found! Save hashes first.")
        return

    with open(DATABASE_FILE, "r") as database:
        original_hashes = json.load(database)

    safe = 0
    modified = 0
    missing = 0
    no_baseline = 0

    report = []

    current_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    report.append("===== FILE INTEGRITY SECURITY REPORT =====")
    report.append(f"Scan Date and Time: {current_time}")
    report.append("")

    for file in FILES:

        file_path = os.path.join(BASE_DIR, file)

        if not os.path.exists(file_path):
            status = "MISSING"
            missing += 1

        elif file not in original_hashes:
            status = "NO BASELINE"
            no_baseline += 1

        else:
            current_hash = calculate_hash(file_path)

            if current_hash == original_hashes[file]:
                status = "SAFE"
                safe += 1
            else:
                status = "MODIFIED"
                modified += 1

        report.append(f"{file} - {status}")

    report.append("")
    report.append("========== SECURITY SUMMARY ==========")
    report.append(f"Total files monitored: {len(FILES)}")
    report.append(f"Safe files: {safe}")
    report.append(f"Modified files: {modified}")
    report.append(f"Missing files: {missing}")
    report.append(f"Files without baseline: {no_baseline}")

    if modified > 0 or missing > 0:
        security_status = "WARNING!"
    elif no_baseline > 0:
        security_status = "INCOMPLETE BASELINE"
    else:
        security_status = "ALL FILES SAFE"

    report.append(f"SECURITY STATUS: {security_status}")
    report.append("======================================")

    os.makedirs(LOG_DIR, exist_ok=True)

    with open(REPORT_FILE, "w") as file:
        file.write("\n".join(report))

    print("\n".join(report))

    print("\nSecurity report saved successfully!")
    print("Location:", REPORT_FILE)
# Automatic monitoring with security logging

# Function to record security events
def write_log(message):

    os.makedirs(LOG_DIR, exist_ok=True)

    current_time = datetime.now().strftime(
        "%Y-%m-%d %H:%M:%S"
    )

    with open(LOG_FILE, "a") as log:
        log.write(f"[{current_time}] {message}\n")

# Create backup copies of monitored files
def create_backups():

    os.makedirs(BACKUP_DIR, exist_ok=True)

    print("\n===== FILE BACKUP SYSTEM =====")

    for file in FILES:

        source_path = os.path.join(BASE_DIR, file)

        backup_path = os.path.join(BACKUP_DIR, file)

        if os.path.exists(source_path):

            shutil.copy2(source_path, backup_path)

            print(file, "- Backup created successfully")

            write_log(f"BACKUP CREATED: {file}")

        else:

            print(file, "- File not found. Backup skipped.")

    print("\nBackup process completed!")
    print("Backup location:", BACKUP_DIR)

# Check available backup files
def check_backups():

    print("\n===== BACKUP VERIFICATION REPORT =====")

    if not os.path.exists(DATABASE_FILE):
        print("Original hash database not found!")
        return

    with open(DATABASE_FILE, "r") as database:
        original_hashes = json.load(database)

    available = 0
    missing = 0
    modified = 0
    no_baseline = 0

    for file in FILES:

        backup_path = os.path.join(BACKUP_DIR, file)

        if not os.path.exists(backup_path):

            print(file, "- BACKUP MISSING")
            missing += 1

        elif file not in original_hashes:

            print(file, "- NO ORIGINAL HASH AVAILABLE")
            no_baseline += 1

        else:

            backup_hash = calculate_hash(backup_path)

            if backup_hash == original_hashes[file]:

                print(file, "- BACKUP VERIFIED")
                available += 1

            else:

                print(file, "- BACKUP MODIFIED!")
                modified += 1

    print("\n========== BACKUP SUMMARY ==========")
    print("Total files:", len(FILES))
    print("Verified backups:", available)
    print("Missing backups:", missing)
    print("Modified backups:", modified)
    print("No original hash:", no_baseline)

    if missing > 0 or modified > 0:
        print("BACKUP STATUS: WARNING!")

    elif no_baseline > 0:
        print("BACKUP STATUS: INCOMPLETE")

    else:
        print("BACKUP STATUS: ALL VERIFIED")

    print("====================================")

# Restore modified or missing files
def restore_files():

    print("\n===== FILE RECOVERY SYSTEM =====")

    if not os.path.exists(DATABASE_FILE):
        print("Original hash database not found!")
        return

    with open(DATABASE_FILE, "r") as database:
        original_hashes = json.load(database)

    for file in FILES:

        file_path = os.path.join(BASE_DIR, file)
        backup_path = os.path.join(BACKUP_DIR, file)

        if file not in original_hashes:
            print(file, "- Cannot restore: original hash unavailable.")
            continue

        if not os.path.exists(backup_path):
            print(file, "- Cannot restore: backup missing.")
            continue

        backup_hash = calculate_hash(backup_path)

        if backup_hash != original_hashes[file]:
            print(file, "- Cannot restore: backup verification failed!")
            continue

        if os.path.exists(file_path):
            current_hash = calculate_hash(file_path)

            if current_hash == original_hashes[file]:
                print(file, "- Already safe. No restoration needed.")
                continue

        shutil.copy2(backup_path, file_path)

        restored_hash = calculate_hash(file_path)

        if restored_hash == original_hashes[file]:
            print(file, "- RESTORED SUCCESSFULLY!")
            write_log(f"RECOVERY SUCCESS: {file} restored from backup.")
        else:
            print(file, "- RESTORATION VERIFICATION FAILED!")
            write_log(f"RECOVERY FAILED: {file}.")

    print("\nRecovery process completed!")

# Automatically recover a modified or missing file
def automatic_recovery(filename):

    file_path = os.path.join(BASE_DIR, filename)
    backup_path = os.path.join(BACKUP_DIR, filename)

    if not os.path.exists(DATABASE_FILE):
        print("Original hash database not found!")
        return

    with open(DATABASE_FILE, "r") as database:
        original_hashes = json.load(database)

    if filename not in original_hashes:
        print(filename, "- No original hash available.")
        return

    if not os.path.exists(backup_path):
        print(filename, "- Backup missing. Cannot recover.")
        return

    backup_hash = calculate_hash(backup_path)

    if backup_hash != original_hashes[filename]:
        print(filename, "- Backup verification failed!")
        return

    shutil.copy2(backup_path, file_path)

    restored_hash = calculate_hash(file_path)

    if restored_hash == original_hashes[filename]:
        print(filename, "- AUTOMATIC RECOVERY SUCCESSFUL!")
        write_log(f"AUTOMATIC RECOVERY SUCCESS: {filename}")
    else:
        print(filename, "- AUTOMATIC RECOVERY FAILED!")
        write_log(f"AUTOMATIC RECOVERY FAILED: {filename}")



def automatic_monitoring():

    if not os.path.exists(DATABASE_FILE):
        print("\nHash database not found! Save hashes first.")
        return

    with open(DATABASE_FILE, "r") as database:
        original_hashes = json.load(database)

    previous_status = {}

    print("\n===== ADVANCED AUTOMATIC MONITORING =====")
    print("Performing initial security scan...")

    # Initial security scan
    for file in FILES:

        file_path = os.path.join(BASE_DIR, file)

        if not os.path.exists(file_path):
            status = "MISSING"

        elif file not in original_hashes:
            status = "NO BASELINE"

        else:
            current_hash = calculate_hash(file_path)

            if current_hash == original_hashes[file]:
                status = "SAFE"
            else:
                status = "MODIFIED"

        current_time = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        if status == "SAFE":
            message = f"SAFE: {file} matches original hash."

        elif status == "MODIFIED":
            message = f"STARTUP ALERT: {file} was already modified!"

        elif status == "MISSING":
            message = f"STARTUP ALERT: {file} is missing!"

        else:
            message = f"WARNING: {file} has no baseline hash."

        print(f"[{current_time}] {message}")
        write_log(message)

        # Automatic recovery during initial scan
        if status == "MODIFIED" or status == "MISSING":

            print("Attempting automatic recovery...")
            automatic_recovery(file)

            # Verify file after recovery
            if os.path.exists(file_path):

                current_hash = calculate_hash(file_path)

                if current_hash == original_hashes[file]:
                    status = "SAFE"

                    print(f"{file} - AUTOMATIC RECOVERY VERIFIED!")
                    write_log(
                        f"AUTOMATIC RECOVERY VERIFIED: {file}"
                    )

        previous_status[file] = status

    print("\nInitial scan completed.")
    print("Continuous monitoring started.")
    print("Monitoring interval: 5 seconds")
    print("Press CTRL + C to stop monitoring.\n")

    write_log("Continuous monitoring started.")

    try:

        while True:

            for file in FILES:

                file_path = os.path.join(BASE_DIR, file)

                if not os.path.exists(file_path):
                    status = "MISSING"

                elif file not in original_hashes:
                    status = "NO BASELINE"

                else:
                    current_hash = calculate_hash(file_path)

                    if current_hash == original_hashes[file]:
                        status = "SAFE"
                    else:
                        status = "MODIFIED"

                if previous_status[file] != status:

                    current_time = datetime.now().strftime(
                        "%Y-%m-%d %H:%M:%S"
                    )

                    if status == "SAFE":
                        message = f"RECOVERED: {file} is unchanged again."

                    elif status == "MODIFIED":
                        message = f"SECURITY ALERT: {file} has been modified!"

                    elif status == "MISSING":
                        message = f"FILE DELETION ALERT: {file} has been deleted or is missing!"
                        write_log(f"FILE DELETION DETECTED: {file}")
                    else:
                        message = f"WARNING: {file} has no baseline hash."

                    print(f"[{current_time}] {message}")
                    write_log(message)

                    # Automatic recovery during continuous monitoring
                    if status == "MODIFIED" or status == "MISSING":

                        print("Attempting automatic recovery...")
                        automatic_recovery(file)

                        # Verify file after recovery
                        if os.path.exists(file_path):

                            current_hash = calculate_hash(file_path)

                            if current_hash == original_hashes[file]:
                                status = "SAFE"

                                print(
                                    f"{file} - AUTOMATIC RECOVERY VERIFIED!"
                                )

                                write_log(
                                    f"AUTOMATIC RECOVERY VERIFIED: {file}"
                                )

                    previous_status[file] = status

            time.sleep(5)

    except KeyboardInterrupt:

        print("\nMonitoring stopped by user.")
        write_log("Automatic monitoring stopped.")




def authorize_file_changes():

    # Verify administrator identity
    if not admin_login():
        print("Only the administrator can authorize file changes.")
        return

    print("\n===== AUTHORIZED FILE MODIFICATION =====")

    if not os.path.exists(DATABASE_FILE):
        print("Original hash database not found!")
        return

    with open(DATABASE_FILE, "r") as database:
        original_hashes = json.load(database)

    # Find actual files registered in the monitoring database
    available_files = []

    for filename in original_hashes:
        file_path = os.path.join(BASE_DIR, filename)

        if os.path.isfile(file_path):
            available_files.append(filename)

    if not available_files:
        print("No registered files found in the project.")
        return

    print("\nSelect a file to authorize:\n")

    for index, filename in enumerate(available_files, start=1):
        print(f"{index}. {filename}")

    print("0. Cancel")

    choice = input("\nEnter file number: ").strip()

    if choice == "0":
        print("Authorization cancelled.")
        return

    if not choice.isdigit() or not (1 <= int(choice) <= len(available_files)):
        print("Invalid selection!")
        return

    filename = available_files[int(choice) - 1]

    file_path = os.path.join(BASE_DIR, filename)

    print("\nSelected file:", filename)

    confirmation = input(
        "Are you sure you want to trust the current file contents? (yes/no): "
    ).strip().lower()

    if confirmation != "yes":
        print("Authorization cancelled.")
        return

    # Calculate new trusted hash
    new_hash = calculate_hash(file_path)

    # Create and verify new backup first
    os.makedirs(BACKUP_DIR, exist_ok=True)

    backup_path = os.path.join(BACKUP_DIR, filename)

    shutil.copy2(file_path, backup_path)

    if calculate_hash(backup_path) != new_hash:
        print("Backup verification failed! Hash database not updated.")
        write_log(f"AUTHORIZATION FAILED: Backup verification failed for {filename}")
        return

    # Update trusted hash after backup verification
    original_hashes[filename] = new_hash

    with open(DATABASE_FILE, "w") as database:
        json.dump(original_hashes, database, indent=4)

    print("\nFILE MODIFICATION AUTHORIZED SUCCESSFULLY!")
    print("New trusted hash saved.")
    print("Backup updated and verified.")

    write_log(f"AUTHORIZED MODIFICATION: {filename}")

    # Calculate new trusted hash
    new_hash = calculate_hash(file_path)

    # Update hash database
    original_hashes[filename] = new_hash

    with open(DATABASE_FILE, "w") as database:
        json.dump(original_hashes, database, indent=4)

    # Update backup
    os.makedirs(BACKUP_DIR, exist_ok=True)

    backup_path = os.path.join(BACKUP_DIR, filename)

    shutil.copy2(file_path, backup_path)

    # Verify backup
    if calculate_hash(backup_path) == new_hash:

        print("\nFILE MODIFICATION AUTHORIZED SUCCESSFULLY!")
        print("New trusted hash saved.")
        print("Backup updated and verified.")

        write_log(f"AUTHORIZED MODIFICATION: {filename}")

    else:
        print("\nWARNING: Backup verification failed!")
        write_log(
            f"AUTHORIZED MODIFICATION BACKUP VERIFICATION FAILED: {filename}"
        )

    # Keep the rest of your existing code below
# View security logs
def view_logs():

    if not os.path.exists(LOG_FILE):
        print("\nNo security logs available yet.")
        return

    print("\n===== SECURITY EVENT LOGS =====")

    with open(LOG_FILE, "r") as log:
        content = log.read()

    if content:
        print(content)
    else:
        print("No events recorded.")
def main():
    # Main menu
    while True:

        print("\n==============================")
        print("     FILE INTEGRITY CHECKER")
        print("==============================")
        print("1. Save Original Hashes")
        print("2. Check File Integrity")
        print("3. Start Automatic Monitoring")
        print("4. View Security Logs")
        print("5. Exit")
        print("6. Create File Backups")
        print("7. Check Backup Files")
        print("8. Restore Modified or Missing Files")
        print("9. Authorize File Modifications")
        choice = input("\nEnter your choice: ")

        if choice == "1":
            save_hashes()

        elif choice == "2":
            check_integrity()

        elif choice == "3":
            automatic_monitoring()

        elif choice == "4":
            view_logs()

        elif choice == "5":
            print("\nExiting program...")
            break
        elif choice == "6":
            create_backups()
        elif choice == "7":
            check_backups()
        elif choice == "8":
            restore_files()
        elif choice == "9":
            authorize_file_changes()

        else:
            print("\nInvalid choice! Try again.")
if __name__ == "__main__":
    main()