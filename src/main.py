#!/usr/bin/env python3
import os
import sys
from typing import List, Tuple

try:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, 
        QLabel, QLineEdit, QPushButton, QTextEdit, QHBoxLayout
    )
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QDragEnterEvent, QDropEvent, QIcon
    HAS_GUI = True
except ImportError:
    HAS_GUI = False

import sys
from pathlib import Path

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        base_path = sys._MEIPASS
    except AttributeError:
        base_path = Path(__file__).parent.parent
    return os.path.join(base_path, relative_path)

sys.path.insert(0, str(Path(__file__).parent))
import hash_utils as hu
sys.path.pop(0)

def clear_console():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(title: str, line_char: str = "─"):
    clear_console()
    width = 60
    print("\n" + line_char * width)
    print(f" {title.center(width - 2)} ")
    print(line_char * width + "\n")

def show_quick_help():
    print("\n" + "─" * 60)
    print("💡 Quick Help")
    print("\n   • Official hash: Get this from the software download page.")
    print("   • File to check: Your downloaded file.")
    print("\n   • Match = File is authentic and undamaged.")
    print("   • No match = File may be corrupted or tampered with.")
    print("─" * 60)
    input("\nPress Enter to continue...")

def friendly_intro():
    print_header("🧩 Welcome to the File Verifier")
    print("This tool helps you check if a file is official and undamaged.\n")
    print("   1. Provide the official hash")
    print("   2. Provide the file to verify")
    print("   3. See the result\n")
    input("Press Enter to start...")

def get_hash_inputs() -> List[str]:
    header = "Step 1: Provide the Official Hash"
    print_header(header)
    
    while True:
        print("Paste the hash, or drag & drop a .txt file containing it.\n")
        user_input = input("👉 Paste hash or drop file (or type 'help'): ")

        if user_input.lower() in {"exit", "quit", "q"}:
            sys.exit("👋 Exiting.")
        if user_input.lower() == "help":
            show_quick_help()
            print_header(header)
            continue
            
        hashes, error = hu.parse_hash_input(user_input)
        if hashes:
            input("\nPress Enter to continue...")
            return hashes
        print(f"\n{error}\n")

def get_file_to_verify() -> str:
    header = "Step 2: Provide the File to Verify"
    print_header(header)
    
    while True:
        print("Drag & drop the file you want to verify.\n")
        file_path = input("👉 Drop file here (or type 'help'): ")

        if file_path.lower() in {"exit", "quit", "q"}:
            sys.exit("👋 Exiting.")
        if file_path.lower() == "help":
            show_quick_help()
            print_header(header)
            continue
            
        path, error = hu.validate_file_path(file_path)
        if path:
            print(f"\n✅ File found: {os.path.basename(path)}")
            input("\nPress Enter to start verification...")
            return path
        print(f"\n{error}\n")

def process_verification(file_path: str, hashes: List[str]):
    print_header("Step 3: Checking... (This may take a moment)")
    
    parsed_hashes = []
    all_possible_algs = set()
    for h in hashes:
        algs_list, norm_hash = hu.detect_algorithm(h)
        parsed_hashes.append((algs_list, norm_hash, h))
        all_possible_algs.update(algs_list)

    compute_algs_set = all_possible_algs or set(a.upper() for a in hu.ALL_KNOWN_ALGS)
    results = hu.compute_hashes(file_path, [a.lower() for a in compute_algs_set])
    if not results:
        print("Could not compute hashes. Exiting verification.")
        return

    print_header("Step 3: Verification Results")
    overall_match_found = False
    
    for algs_list, norm_hash, original_hash in parsed_hashes:
        hash_matched = False
        
        if algs_list:
            for alg in algs_list:
                actual_hash = results.get(alg.upper())
                if actual_hash and actual_hash.lower() == norm_hash:
                    print("=" * 60)
                    print("  ✅ VERIFIED")
                    print("  This file is official and undamaged.")
                    print(f"\n   Matched Algorithm: {alg.upper()}")
                    print(f"   Hash: {actual_hash}")
                    print("=" * 60 + "\n")
                    overall_match_found = True
                    hash_matched = True
                    break
        else:
            for actual_alg, actual_hash in results.items():
                if actual_hash.lower() == norm_hash:
                    print("=" * 60)
                    print(f"  ✅ VERIFIED (using {actual_alg.upper()})")
                    print("  This file is official and undamaged.")
                    print(f"\n   Hash: {actual_hash}")
                    print("=" * 60 + "\n")
                    overall_match_found = True
                    hash_matched = True
                    break

        if not hash_matched:
            if overall_match_found:
                continue

            print("=" * 60)
            print("  ❌ NO MATCH")
            print("  This file may be corrupted or from a different source.\n")
            print(f"   Provided Hash: {norm_hash}")
            print("=" * 60 + "\n")

    if not overall_match_found:
        print("\n⚠️ Verification failed for all provided hashes.")
    else:
        print("\n✨ Verification complete.")

def run_interactive():
    friendly_intro()
    while True:
        hashes = get_hash_inputs()
        file_path = get_file_to_verify()
        process_verification(file_path, hashes)
        
        print("\n" + "─" * 60)
        again = input("Verify another file? (y/n): ").strip().lower()
        if again not in ("y", "yes"):
            print("👋 Goodbye!")
            break

def run_cli():
    clear_console()
    print("Running in CLI mode...\n")
    
    if len(sys.argv) not in (2, 3):
        print(f"Usage: python {sys.argv[0]} <file> [hash]")
        sys.exit(1)
    
    file_path, error = hu.validate_file_path(sys.argv[1])
    if error:
        print(error)
        sys.exit(1)

    if len(sys.argv) == 3:
        hashes, error = hu.parse_hash_input(sys.argv[2])
        if error:
            print(error)
            sys.exit(1)
    else:
        print("⚠️ No hash provided. Please supply a hash.")
        sys.exit(1)

    process_verification(file_path, hashes)

if HAS_GUI:
    class DropLabel(QLabel):
        def __init__(self, parent=None):
            super().__init__("Drag & Drop File Here", parent)
            self.setAlignment(Qt.AlignCenter)
            self.setStyleSheet("""
                QLabel {
                    border: 2px dashed #aaa;
                    border-radius: 10px;
                    padding: 20px;
                    background-color: #f9f9f9;
                    color: #555;
                    font-size: 16px;
                }
            """)
            self.setAcceptDrops(True)
            self.file_path = None

        def dragEnterEvent(self, event: QDragEnterEvent):
            if event.mimeData().hasUrls():
                event.acceptProposedAction()

        def dropEvent(self, event: QDropEvent):
            urls = event.mimeData().urls()
            if urls:
                path = urls[0].toLocalFile()
                self.file_path = path
                self.setText(f"Selected: {os.path.basename(path)}")

    class FileVerifierWindow(QMainWindow):
        def __init__(self):
            super().__init__()
            self.setWindowTitle("File Verifier")
            self.setMinimumSize(500, 450)
            
            main_widget = QWidget()
            self.setCentralWidget(main_widget)
            layout = QVBoxLayout(main_widget)
            layout.setContentsMargins(20, 20, 20, 20)
            layout.setSpacing(15)
            
            title = QLabel("🧩 File Verifier")
            title.setStyleSheet("font-size: 24px; font-weight: bold; color: #333;")
            title.setAlignment(Qt.AlignCenter)
            layout.addWidget(title)
            
            self.hash_input = QLineEdit()
            self.hash_input.setPlaceholderText("Paste the official hash here...")
            self.hash_input.setStyleSheet("padding: 10px; font-size: 14px; border: 1px solid #ccc; border-radius: 5px;")
            layout.addWidget(self.hash_input)
            
            self.drop_label = DropLabel(self)
            layout.addWidget(self.drop_label)
            
            self.verify_btn = QPushButton("Verify File")
            self.verify_btn.setStyleSheet("""
                QPushButton {
                    background-color: #0078D7;
                    color: white;
                    padding: 12px;
                    border-radius: 5px;
                    font-size: 16px;
                    font-weight: bold;
                    border: none;
                }
                QPushButton:hover {
                    background-color: #005A9E;
                }
            """)
            self.verify_btn.clicked.connect(self.verify_file)
            layout.addWidget(self.verify_btn)
            
            self.result_box = QTextEdit()
            self.result_box.setReadOnly(True)
            self.result_box.setStyleSheet("""
                QTextEdit {
                    font-family: Consolas, monospace; 
                    font-size: 14px; 
                    background-color: #1e1e1e; 
                    color: #d4d4d4;
                    padding: 10px;
                    border-radius: 5px;
                }
            """)
            layout.addWidget(self.result_box)

        def verify_file(self):
            hash_text = self.hash_input.text().strip()
            file_path = self.drop_label.file_path
            
            if not hash_text:
                self.result_box.setText("⚠️ Please provide a hash to verify against.")
                return
                
            if not file_path:
                self.result_box.setText("⚠️ Please drag and drop a file to verify.")
                return
                
            hashes, error = hu.parse_hash_input(hash_text)
            if error:
                self.result_box.setText(error)
                return
                
            path, error = hu.validate_file_path(file_path)
            if error:
                self.result_box.setText(error)
                return
                
            self.result_box.setText("⏳ Checking... Please wait.")
            QApplication.processEvents()
            
            parsed_hashes = []
            all_possible_algs = set()
            for h in hashes:
                algs_list, norm_hash = hu.detect_algorithm(h)
                parsed_hashes.append((algs_list, norm_hash, h))
                all_possible_algs.update(algs_list)
                
            compute_algs_set = all_possible_algs or set(a.upper() for a in hu.ALL_KNOWN_ALGS)
            results = hu.compute_hashes(path, [a.lower() for a in compute_algs_set])
            
            if not results:
                self.result_box.setText("❌ Could not compute hashes.")
                return
                
            output = ""
            overall_match_found = False
            
            for algs_list, norm_hash, original_hash in parsed_hashes:
                hash_matched = False
                if algs_list:
                    for alg in algs_list:
                        actual_hash = results.get(alg.upper())
                        if actual_hash and actual_hash.lower() == norm_hash:
                            output += "✅ VERIFIED\nThis file is official and undamaged.\n"
                            output += f"\nMatched Algorithm: {alg.upper()}\nHash: {actual_hash}\n"
                            overall_match_found = True
                            hash_matched = True
                            break
                else:
                    for actual_alg, actual_hash in results.items():
                        if actual_hash.lower() == norm_hash:
                            output += f"✅ VERIFIED (using {actual_alg.upper()})\nThis file is official and undamaged.\n"
                            output += f"\nHash: {actual_hash}\n"
                            overall_match_found = True
                            hash_matched = True
                            break
                            
                if not hash_matched:
                    if not overall_match_found:
                        output += "❌ NO MATCH\nThis file may be corrupted or from a different source.\n"
                        output += f"\nProvided Hash: {norm_hash}\n"
                        
            if not overall_match_found:
                output += "\n⚠️ Verification failed for all provided hashes."
            else:
                output += "\n✨ Verification complete."
                
            self.result_box.setText(output)

def run_gui():
    app = QApplication(sys.argv)
    
    icon_path = resource_path(os.path.join("assets", "hash.ico"))
    if os.path.exists(icon_path):
        app.setWindowIcon(QIcon(icon_path))
        
    window = FileVerifierWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    if len(sys.argv) > 1:
        run_cli()
    else:
        if HAS_GUI:
            run_gui()
        else:
            try:
                run_interactive()
            except KeyboardInterrupt:
                print("\n👋 Exiting.")
                sys.exit(0)
