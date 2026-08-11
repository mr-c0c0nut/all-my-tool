import tkinter as tk
from tkinter import ttk, messagebox
import asyncio
import threading
import aiohttp
import time
import base64

# ==============================================================================
# SEED & AUTH SYSTEM
# ==============================================================================
PART_1 = base64.b64decode(b'TQ==').decode('utf-8')
_DUMMY_DATA = ["ALPHA", "BETA", "ARCHIE", "DELTA"]
PART_2 = _DUMMY_DATA[2][2]
PART_3 = chr(68 + 1)

def verify_access_key(user_input: str) -> bool:
    constructed_key = f"{PART_1}{PART_2}{PART_3}"
    return user_input.strip() == constructed_key

# ==============================================================================
# DATABASE TARGETS (USERNAME & EMAIL OSINT)
# ==============================================================================
USERNAME_SITES = {
    "GitHub Profile & Repos": "https://github.com/{}",
    "GitHub Search API (Multi-Result)": "https://api.github.com/search/users?q={}",
    "Reddit User": "https://www.reddit.com/user/{}",
    "Docker Hub": "https://hub.docker.com/u/{}/",
    "Chess.com": "https://www.chess.com/member/{}",
    "Codecademy": "https://www.codecademy.com/profiles/{}",
    "Dev.to": "https://dev.to/{}",
    "Disqus": "https://disqus.com/{}",
    "Fiverr": "https://www.fiverr.com/{}",
    "GitLab": "https://gitlab.com/{}",
    "Gravatar": "https://en.gravatar.com/{}",
    "Medium": "https://medium.com/@{}",
    "Patreon": "https://www.patreon.com/{}",
    "Replit": "https://replit.com/@{}",
    "Scratch": "https://scratch.mit.edu/users/{}",
    "Snapchat": "https://www.snapchat.com/add/{}",
    "Spotify": "https://open.spotify.com/user/{}",
    "Steam": "https://steamcommunity.com/id/{}",
    "Telegram": "https://t.me/{}",
    "TikTok": "https://www.tiktok.com/@{}",
    "TryHackMe": "https://tryhackme.com/p/{}",
    "YouTube": "https://www.youtube.com/@{}",
}

EMAIL_SERVICES = {
    "Gravatar Profile": "https://en.gravatar.com/{}",
    "GitHub Email Search (Multi-Result)": "https://api.github.com/search/users?q={}+in:email",
    "HaveIBeenPwned API": "https://haveibeenpwned.com/api/v3/breachedaccount/{}",
}

LOGO_ASCII = """
███╗   ███╗ ██████╗ ███████╗
████╗ ████║██╔════╝ ██╔════╝
██╔████╔██║██║      █████╗  
██║╚██╔╝██║██║      ██╔══╝  
██║ ╚═╝ ██║╚██████╗ ███████╗
╚═╝     ╚═╝ ╚═════╝ ╚══════╝
"""

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}

# ==============================================================================
# GIAO DIỆN CHÍNH TKINTER
# ==============================================================================
class HackerSherlockApp:
    def __init__(self, root):
        self.root = root
        self.root.title("MCE // OSINT MULTI-TOOL PROTOCOL v4.0")
        self.root.geometry("980x750")
        self.root.configure(bg="#000000")

        self.BG = "#000000"
        self.FG = "#00FF66"      # Bright Neon Green
        self.FG_DARK = "#008833" # Dim Green
        self.RED = "#FF3333"     # Alert Red
        self.YELLOW = "#FFFF00"  # Warning Yellow
        self.BLUE = "#00CCFF"    # Info Blue
        
        self.is_scanning = False
        self.logo_animating = False
        self.setup_login_screen()

    def setup_login_screen(self):
        self.clear_frame()
        self.logo_animating = False

        self.login_frame = tk.Frame(self.root, bg=self.BG)
        self.login_frame.pack(expand=True)

        logo_lbl = tk.Label(self.login_frame, text=LOGO_ASCII, fg=self.FG, bg=self.BG, font=("Courier", 10, "bold"), justify="left")
        logo_lbl.pack(pady=10)

        pass_lbl = tk.Label(self.login_frame, text="[ SECURITY GATEWAY ] ENTER AUTHORIZATION KEY:", fg=self.FG, bg=self.BG, font=("Courier", 11, "bold"))
        pass_lbl.pack(pady=5)

        self.pass_entry = tk.Entry(self.login_frame, show="*", bg="#051505", fg=self.FG, insertbackground=self.FG, font=("Courier", 12), justify="center", width=25, relief="solid", bd=1)
        self.pass_entry.pack(pady=10)
        self.pass_entry.focus()
        self.pass_entry.bind("<Return>", lambda e: self.check_login())

        btn_login = tk.Button(self.login_frame, text="[ AUTHENTICATE ]", command=self.check_login, bg="#002200", fg=self.FG, activebackground=self.FG, activeforeground=self.BG, font=("Courier", 11, "bold"), bd=1, cursor="hand2")
        btn_login.pack(pady=5)

        self.login_msg = tk.Label(self.login_frame, text="", fg=self.RED, bg=self.BG, font=("Courier", 10, "bold"))
        self.login_msg.pack(pady=5)

    def check_login(self):
        entered_key = self.pass_entry.get()
        if verify_access_key(entered_key):
            self.setup_main_screen()
        else:
            self.login_msg.config(text="ACCESS DENIED: INVALID KEY!")
            self.pass_entry.delete(0, tk.END)

    def setup_main_screen(self):
        self.clear_frame()

        # Top Banner với Logo Typewriter Loop
        top_frame = tk.Frame(self.root, bg=self.BG)
        top_frame.pack(fill="x", padx=15, pady=5)

        self.logo_lbl = tk.Label(top_frame, text="", fg=self.FG, bg=self.BG, font=("Courier", 8, "bold"), justify="left", height=7, width=32)
        self.logo_lbl.pack(side="left")

        # Kích hoạt Animation Logo
        self.logo_animating = True
        threading.Thread(target=self.animate_logo_loop, daemon=True).start()

        info_lbl = tk.Label(top_frame, text="MCE OSINT ENGINE v4.0\n---------------------\nMULTIPLE RESULTS SUPPORT\nUSERNAME TYPE FILTER\nDYNAMIC GUI ANIMATION", fg=self.FG_DARK, bg=self.BG, font=("Courier", 9, "bold"), justify="right")
        info_lbl.pack(side="right", padx=10)

        # Control Panel - Hàng 1: Chế độ OSINT (Username / Email)
        control_frame = tk.Frame(self.root, bg=self.BG)
        control_frame.pack(fill="x", padx=15, pady=5)

        mode_lbl = tk.Label(control_frame, text="MODE > ", fg=self.FG, bg=self.BG, font=("Courier", 11, "bold"))
        mode_lbl.pack(side="left")

        self.mode_var = tk.StringVar(value="USERNAME OSINT")
        mode_selector = ttk.Combobox(control_frame, textvariable=self.mode_var, values=["USERNAME OSINT", "EMAIL OSINT"], state="readonly", width=16, font=("Courier", 10, "bold"))
        mode_selector.pack(side="left", padx=5)

        # Target Input
        lbl = tk.Label(control_frame, text=" TARGET > ", fg=self.FG, bg=self.BG, font=("Courier", 11, "bold"))
        lbl.pack(side="left")

        self.user_entry = tk.Entry(control_frame, bg="#051505", fg=self.FG, insertbackground=self.FG, font=("Courier", 11, "bold"), relief="solid", bd=1)
        self.user_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.user_entry.bind("<Return>", lambda e: self.start_scan_thread())

        self.btn_scan = tk.Button(control_frame, text="[ EXECUTE ]", command=self.start_scan_thread, bg="#003300", fg=self.FG, activebackground=self.FG, activeforeground=self.BG, font=("Courier", 11, "bold"), bd=1, cursor="hand2")
        self.btn_scan.pack(side="right", padx=5)

        # Control Panel - Hàng 2: Bộ 3 nút chọn Chế độ Username (Original / Nickname / Both)
        type_frame = tk.Frame(self.root, bg="#031003", bd=1, relief="solid")
        type_frame.pack(fill="x", padx=15, pady=2)

        type_lbl = tk.Label(type_frame, text=" [USERNAME TYPE]: ", fg=self.YELLOW, bg="#031003", font=("Courier", 9, "bold"))
        type_lbl.pack(side="left", padx=5, pady=3)

        # Mặc định chọn 'both' (Chế độ thứ 3)
        self.name_type_var = tk.StringVar(value="both")

        r1 = tk.Radiobutton(type_frame, text="Original Name", variable=self.name_type_var, value="original", bg="#031003", fg=self.FG, selectcolor="#002200", activebackground="#031003", activeforeground=self.FG, font=("Courier", 9, "bold"))
        r1.pack(side="left", padx=10)

        r2 = tk.Radiobutton(type_frame, text="Nickname", variable=self.name_type_var, value="nickname", bg="#031003", fg=self.FG, selectcolor="#002200", activebackground="#031003", activeforeground=self.FG, font=("Courier", 9, "bold"))
        r2.pack(side="left", padx=10)

        r3 = tk.Radiobutton(type_frame, text="Both (Default)", variable=self.name_type_var, value="both", bg="#031003", fg=self.FG, selectcolor="#002200", activebackground="#031003", activeforeground=self.FG, font=("Courier", 9, "bold"))
        r3.pack(side="left", padx=10)

        # Terminal Display
        terminal_frame = tk.Frame(self.root, bg=self.BG, bd=1, relief="solid")
        terminal_frame.pack(fill="both", expand=True, padx=15, pady=10)

        self.terminal = tk.Text(terminal_frame, bg="#000000", fg=self.FG, font=("Courier", 10), insertbackground=self.FG, state="disabled", wrap="word")
        self.terminal.pack(side="left", fill="both", expand=True)

        scrollbar = ttk.Scrollbar(terminal_frame, command=self.terminal.yview)
        scrollbar.pack(side="right", fill="y")
        self.terminal.config(yscrollcommand=scrollbar.set)

        # Tags cho màu sắc terminal
        self.terminal.tag_config("FOUND", foreground=self.FG, font=("Courier", 10, "bold"))
        self.terminal.tag_config("MULTI", foreground=self.BLUE, font=("Courier", 10, "bold"))
        self.terminal.tag_config("NOT_FOUND", foreground="#005500")
        self.terminal.tag_config("WARN", foreground=self.YELLOW)
        self.terminal.tag_config("ERROR", foreground=self.RED)
        self.terminal.tag_config("INFO", foreground=self.BLUE, font=("Courier", 10, "bold"))

        # Status Bar
        self.status_lbl = tk.Label(self.root, text="READY. DEFAULT MODE: BOTH NAMES ACTIVE.", fg=self.FG_DARK, bg=self.BG, font=("Courier", 9, "bold"), anchor="w")
        self.status_lbl.pack(fill="x", padx=15, pady=5)

    # --------------------------------------------------------------------------
    # ANIMATION ĐÁNH CHỮ & XÓA CHỮ LOGO LIÊN TỤC
    # --------------------------------------------------------------------------
    def animate_logo_loop(self):
        full_logo = LOGO_ASCII.strip("\n")
        lines = full_logo.split("\n")
        
        while self.logo_animating:
            # Typewriter In (Đánh chữ)
            for i in range(1, len(lines) + 1):
                if not self.logo_animating:
                    return
                current_text = "\n".join(lines[:i])
                self.logo_lbl.config(text=current_text)
                time.sleep(0.08)
            
            time.sleep(1.5) # Giữ nguyên logo đầy đủ trong 1.5s

            # Typewriter Erase (Xóa chữ từ dưới lên)
            for i in range(len(lines) - 1, -1, -1):
                if not self.logo_animating:
                    return
                current_text = "\n".join(lines[:i])
                self.logo_lbl.config(text=current_text)
                time.sleep(0.05)

            time.sleep(0.5)

    def type_text(self, text, tag=None, delay=0.005):
        self.terminal.config(state="normal")
        for char in text:
            if tag:
                self.terminal.insert(tk.END, char, tag)
            else:
                self.terminal.insert(tk.END, char)
            self.terminal.see(tk.END)
            self.root.update_idletasks()
            time.sleep(delay)
        self.terminal.insert(tk.END, "\n")
        self.terminal.config(state="disabled")

    def append_text(self, text, tag=None):
        self.terminal.config(state="normal")
        if tag:
            self.terminal.insert(tk.END, text + "\n", tag)
        else:
            self.terminal.insert(tk.END, text + "\n")
        self.terminal.see(tk.END)
        self.terminal.config(state="disabled")

    def clear_frame(self):
        self.logo_animating = False
        for widget in self.root.winfo_children():
            widget.destroy()

    # --------------------------------------------------------------------------
    # ASYNC SCANNING ENGINE VỚI MULTI-RESULTS & VARIANT GENERATION
    # --------------------------------------------------------------------------
    def generate_targets(self, raw_input, name_type):
        """Tạo danh sách username cần quét tùy theo chế độ nút bấm."""
        targets = []
        clean = raw_input.strip()
        
        if name_type == "original":
            targets.append(clean)
        elif name_type == "nickname":
            # Tạo các biến thể biệt danh thường gặp
            targets.extend([f"{clean}_official", f"real_{clean}", f"{clean}123", f"the_{clean}"])
        else:  # 'both'
            targets.append(clean)
            targets.extend([f"{clean}_official", f"real_{clean}", f"{clean}123"])
            
        return list(dict.fromkeys(targets)) # Loại bỏ trùng lặp

    def start_scan_thread(self):
        if self.is_scanning:
            return
        
        target_input = self.user_entry.get().strip()
        if not target_input:
            messagebox.showwarning("WARNING", "Please enter a target username or email!")
            return

        mode = self.mode_var.get()
        name_type = self.name_type_var.get()

        self.is_scanning = True
        self.btn_scan.config(state="disabled")
        self.terminal.config(state="normal")
        self.terminal.delete("1.0", tk.END)
        self.terminal.config(state="disabled")

        threading.Thread(target=self.run_async_loop, args=(mode, name_type, target_input), daemon=True).start()

    def run_async_loop(self, mode, name_type, target_input):
        asyncio.run(self.scan_process(mode, name_type, target_input))

    async def check_site(self, session, site_name, url_template, username):
        url = url_template.format(username)
        try:
            async with session.get(url, headers=HEADERS, timeout=8, allow_redirects=True) as response:
                # Xử lý Endpoint trả về nhiều kết quả dạng JSON (API Search)
                if "api.github.com/search" in url:
                    if response.status == 200:
                        data = await response.json()
                        total_count = data.get("total_count", 0)
                        items = data.get("items", [])
                        if total_count > 0:
                            self.append_text(f"[+] [MULTI-RESULTS FOUND] {site_name} -> {total_count} Matches:", "MULTI")
                            for item in items[:5]: # Hiển thị tối đa 5 kết quả đầu tiên
                                self.append_text(f"    ├─ User: {item.get('login')} | Profile: {item.get('html_url')}", "MULTI")
                        else:
                            self.append_text(f"[-] [NOT FOUND] {site_name} ({username})", "NOT_FOUND")
                    return

                # Xử lý trang Web thông thường (Check Status Code 200)
                if response.status == 200:
                    self.append_text(f"[+] [FOUND] [{username}] {site_name}: {url}", "FOUND")
                elif response.status in (404, 410):
                    self.append_text(f"[-] [NOT FOUND] [{username}] {site_name}", "NOT_FOUND")
                elif response.status == 403:
                    self.append_text(f"[?] [PROTECTED/403] [{username}] {site_name}", "WARN")
                else:
                    self.append_text(f"[?] [{response.status}] [{username}] {site_name}", "WARN")
        except asyncio.TimeoutError:
            self.append_text(f"[!] [TIMEOUT] [{username}] {site_name}", "ERROR")
        except Exception:
            self.append_text(f"[!] [ERROR] [{username}] {site_name}", "ERROR")

    async def scan_process(self, mode, name_type, target_input):
        targets = self.generate_targets(target_input, name_type) if mode == "USERNAME OSINT" else [target_input]
        
        self.status_lbl.config(text=f"SCANNING [{mode}] FOR {len(targets)} TARGET VARIANT(S)...")
        
        self.type_text(f"[*] INITIALIZING RECON ENGINE v4.0...", "INFO")
        self.type_text(f"[*] MODE: {mode} | USERNAME OPTION: {name_type.upper()}", "INFO")
        self.type_text(f"[*] TARGET LIST: {', '.join(targets)}\n", "INFO")
        time.sleep(0.2)

        sites_to_scan = USERNAME_SITES if mode == "USERNAME OSINT" else EMAIL_SERVICES

        async with aiohttp.ClientSession() as session:
            tasks = []
            for target in targets:
                for name, template in sites_to_scan.items():
                    tasks.append(self.check_site(session, name, template, target))
            await asyncio.gather(*tasks)

        self.type_text("\n[+] RECONNAISSANCE PROCESS COMPLETED.", "FOUND")
        self.status_lbl.config(text="SCAN COMPLETED. READY FOR NEXT INSTRUCTION.")
        self.is_scanning = False
        self.btn_scan.config(state="normal")

# ==============================================================================
# ENTRY POINT
# ==============================================================================
if __name__ == "__main__":
    root = tk.Tk()
    app = HackerSherlockApp(root)
    root.mainloop()
