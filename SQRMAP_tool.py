import tkinter as tk
from tkinter import ttk
import subprocess
import threading
import os

print(os.path.exists(
r"C:\Users\ADMIN\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.12_qbz5n2kfra8p0\LocalCache\local-packages\Python312\Scripts\sqlmap.exe"))

class SQLMapHackerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("MCE - SQLINJECTION SCANNER TERMINAL")
        self.root.geometry("750x650")
        self.root.resizable(False, False)

        # Bảng màu Hacker Matrix
        self.COLOR_BG = "#0A0A0A"          # Đen sẫm nền chính
        self.COLOR_ACCENT = "#00FF66"      # Xanh lá Neon
        self.COLOR_DARK_GREEN = "#052210"   # Xanh lục đậm làm viền
        self.COLOR_PANEL = "#0D1110"        # Nền khung nhập liệu

        self.root.configure(bg=self.COLOR_BG)

        # ASCII Logo MCE
        self.ASCII_LOGO = """
███╗   ███╗ ██████╗███████╗
████╗ ████║██╔════╝██╔════╝
██╔████╔██║██║     █████╗  
██║╚██╔╝██║██║     ██╔══╝  
██║ ╚═╝ ██║╚██████╗███████╗
╚═╝     ╚═╝ ╚═════╝╚══════╝
        """

        self.create_widgets()

        # Hiệu ứng gõ chữ ASCII Logo khi khởi chạy
        self.root.after(200, self.start_typing_logo)

    def create_widgets(self):
        # 1. Khung hiển thị ASCII Logo
        self.logo_label = tk.Label(
            self.root,
            text="",
            font=("Courier", 11, "bold"),
            fg=self.COLOR_ACCENT,
            bg=self.COLOR_BG,
            justify="left"
        )
        self.logo_label.pack(pady=(15, 0))

        # Subtitle
        self.sub_title = tk.Label(
            self.root,
            text="[ SYSTEM INITIALIZED - SQLMAP INTERFACE ]",
            font=("Courier", 10, "bold"),
            fg="#00AA44",
            bg=self.COLOR_BG
        )
        self.sub_title.pack(pady=(0, 10))

        # 2. Khung nhập liệu (Form Container)
        form_frame = tk.Frame(
            self.root,
            bg=self.COLOR_PANEL,
            highlightbackground=self.COLOR_DARK_GREEN,
            highlightthickness=1,
            bd=0
        )
        form_frame.pack(fill="x", padx=20, pady=5)

        entry_label = tk.Label(
            form_frame,
            text="> Enter Target Domain / URL:",
            font=("Courier", 11, "bold"),
            fg=self.COLOR_ACCENT,
            bg=self.COLOR_PANEL
        )
        entry_label.pack(anchor="w", padx=15, pady=(10, 2))

        # Ô nhập Target
        self.input_entry = tk.Entry(
            form_frame,
            font=("Courier", 11),
            bg="#050806",
            fg=self.COLOR_ACCENT,
            insertbackground=self.COLOR_ACCENT, # Con trỏ chuột màu xanh
            highlightbackground=self.COLOR_DARK_GREEN,
            highlightcolor=self.COLOR_ACCENT,
            highlightthickness=1,
            bd=0
        )
        self.input_entry.pack(fill="x", padx=15, pady=(0, 12), ipady=5)
        self.input_entry.insert(0, "http://testphp.vulnweb.com/artists.php?artist=1")

        # 3. Nút bấm Thực thi
        self.btn_run = tk.Button(
            self.root,
            text="[ EXECUTE SQLMAP SCAN ]",
            font=("Courier", 11, "bold"),
            bg="#003311",
            fg=self.COLOR_ACCENT,
            activebackground=self.COLOR_DARK_GREEN,
            activeforeground=self.COLOR_ACCENT,
            highlightbackground=self.COLOR_ACCENT,
            highlightthickness=1,
            bd=0,
            cursor="hand2",
            command=self.start_scan_thread
        )
        self.btn_run.pack(padx=20, pady=10, fill="x", ipady=6)

        # 4. Khung log hiển thị kết quả (Console Output Window)
        self.log_box = tk.Text(
            self.root,
            font=("Courier", 10),
            bg="#050806",
            fg=self.COLOR_ACCENT,
            insertbackground=self.COLOR_ACCENT,
            highlightbackground=self.COLOR_DARK_GREEN,
            highlightthickness=1,
            bd=0
        )
        self.log_box.pack(fill="both", expand=True, padx=20, pady=(0, 15))
        self.log_box.insert("end", "[+] Terminal Logs ready...\n")
        self.log_box.configure(state="disabled")

    # --- HIỆU ỨNG GÕ CHỮ (TYPING ANIMATION) FOR LOGO ---
    def start_typing_logo(self):
        self.type_char(self.ASCII_LOGO, 0)

    def type_char(self, text, index):
        if index <= len(text):
            self.logo_label.config(text=text[:index])
            self.root.after(4, lambda: self.type_char(text, index + 1))

    # --- HÀM GHI LOG LÊN MÀN HÌNH TERMINAL GUI ---
    def log_message(self, message):
        self.log_box.configure(state="normal")
        self.log_box.insert("end", message)
        self.log_box.see("end")  # Tự động cuộn xuống dòng mới nhất
        self.log_box.configure(state="disabled")

    # --- TẠO LUỒNG PHỤ CHẠY SQLMAP (KHÔNG LÀM TREO GIAO DIỆN) ---
    def start_scan_thread(self):
        target = self.input_entry.get().strip()

        if not target:
            self.log_message("\n[-] Tên miền không được để trống!\n")
            return

        # Giữ nguyên logic tự động thêm http:// của bạn
        if not target.startswith("http://") and not target.startswith("https://"):
            target = "http://" + target

        # Khóa nút bấm khi đang quét
        self.btn_run.config(state="disabled", text="[ SCANNING IN PROGRESS... ]", bg="#111111")

        # Chạy sqlmap trong thread phụ
        threading.Thread(target=self.run_sqlmap_core, args=(target,), daemon=True).start()

    # --- LÕI XỬ LÝ SQLMAP (GIỮ NGUYÊN CODE CỦA BẠN) ---
    def run_sqlmap_core(self, target):
        self.log_message(f"\n[+] Mục tiêu: {target}")
        self.log_message("\n[+] Đang chạy SQLMap, vui lòng chờ...\n" + "="*50 + "\n")

        # Đường dẫn tới SQLMap của bạn
        command = [
            r"C:\Users\ADMIN\AppData\Local\Packages\PythonSoftwareFoundation.Python.3.12_qbz5n2kfra8p0\LocalCache\local-packages\Python312\Scripts\sqlmap.exe",
            "-u",
            target,
            "--batch",
            "--random-agent"
        ]

        try:
            process = subprocess.Popen(
                command,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding='utf-8',
                errors='replace'
            )

            for line in process.stdout:
                self.log_message(line)

            process.wait()
            self.log_message("\n" + "="*50 + "\n[+] Hoàn tất quá trình quét!\n")

        except FileNotFoundError:
            self.log_message("\n[!] LỖI: Không tìm thấy lệnh 'sqlmap'. Hãy kiểm tra lại đường dẫn file .exe.\n")
        except Exception as e:
            self.log_message(f"\n[!] Có lỗi xảy ra: {e}\n")

        # Mở lại nút bấm sau khi hoàn thành
        self.btn_run.config(state="normal", text="[ EXECUTE SQLMAP SCAN ]", bg="#003311")


if __name__ == "__main__":
    root = tk.Tk()
    app = SQLMapHackerGUI(root)
    root.mainloop()
