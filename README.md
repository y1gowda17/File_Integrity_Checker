# File_Integrity_Checker
# 🔐 File Integrity Checker

A Python-based File Integrity Monitoring System designed to detect unauthorized modifications to files using **SHA-256 cryptographic hashing**.

## 📌 Project Overview

The File Integrity Checker is a cybersecurity project that monitors important files and detects whether they have been modified, deleted, or remain unchanged.

It generates cryptographic hash values for files and compares them against previously saved hash values to identify suspicious changes.

## ✨ Features

- **SHA-256 Hashing:** Generates unique hash values for monitored files.
- **File Integrity Verification:** Detects unauthorized file modifications.
- **Multiple File Monitoring:** Monitors multiple files simultaneously.
- **Automatic Monitoring:** Checks file integrity automatically.
- **Security Logging:** Records security-related events.
- **Integrity Reports:** Generates reports showing file status.
- **Backup and Restore:** Supports backup and recovery of files.
- **Admin Authorization:** Allows authorized file modifications.
- **Graphical User Interface:** Provides an easy-to-use GUI.

## 🛠️ Technologies Used

- Python
- Tkinter (GUI)
- SHA-256 (Hashlib)
- JSON
- Operating System (OS) module
- Time and DateTime modules

## 📂 Project Structure

```text
File-Integrity-Checker/
│
├── plc.py
├── gui.py
├── sample.txt
├── student_records.txt
├── college_marks.txt
│
├── database/
│   └── hash_database.json
│
├── README.md
└── .gitignore
```

## ⚙️ Installation and Execution

### 1. Install Python

Download and install Python from:

https://www.python.org/downloads/

### 2. Clone the Repository

```bash
git clone https://github.com/YOUR-USERNAME/File-Integrity-Checker.git
```

### 3. Navigate to the Project Folder

```bash
cd File-Integrity-Checker
```

### 4. Run the Application

To launch the graphical interface:

```bash
python gui.py
```

To run the command-line version:

```bash
python plc.py
```

## 🔍 How It Works

1. The application calculates the SHA-256 hash of each monitored file.
2. Original hash values are saved in a database.
3. The application recalculates hashes during integrity verification.
4. New hash values are compared with the original values.
5. Any mismatch indicates that the file has been modified.
6. Security logs and integrity reports record detected changes.

## 🎯 Project Objective

The main objective of this project is to demonstrate how cryptographic hashing can be used to monitor file integrity and identify unauthorized changes, helping improve basic data security.

## 👨‍💻 Author

**Yashas Gowda M**

Project: File Integrity Checker

## 📄 License

This project is available for educational and learning purposes.
