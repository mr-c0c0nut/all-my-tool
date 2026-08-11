import tkinter as tk
import cv2
import requests
import numpy as np
from PIL import Image, ImageTk
import threading
import time

class CyberEyeApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CYBER-EYE // CONTROL TERMINAL")
        self.root.geometry("1050x700")
        self.root.configure(bg="#050505")  # Phủ nền đen tuyền

        self.is_running = False
        self.cap = None

        # Tông màu chủ đạo: Đen (#050505) và Xanh lá bright (#00FF66)
        self.bg_color = "#050505"
        self.fg_color = "#00FF66"
        self.panel_bg = "#0A0A0A"

        self.setup_ui()

    def setup_ui(self):
        # 1. BẢNG BANNER ASCII "MCE" NGAY ĐẦU CỬA SỔ
        banner_ascii = r"""
███╗   ███╗ ██████╗███████╗
████╗ ████║██╔════╝██╔════╝
██╔████╔██║██║     █████╗  
██║╚██╔╝██║██║     ██╔══╝  
██║ ╚═╝ ██║╚██████╗███████╗
╚═╝     ╚═╝ ╚═════╝╚══════╝"""

        banner_frame = tk.Frame(self.root, bg=self.bg_color)
        banner_frame.pack(side=tk.TOP, fill=tk.X, padx=10, pady=2)

        # In banner ASCII xanh lá
        lbl_banner = tk.Label(
            banner_frame, text=banner_ascii, font=("Courier", 10, "bold"),
            fg=self.fg_color, bg=self.bg_color, justify=tk.LEFT
        )
        lbl_banner.pack(anchor="w")

        lbl_sub = tk.Label(
            banner_frame, text="=== CYBER-EYE TERMINAL v2.5 // CAMERA RECONNAISSANCE HUB ===",
            font=("Consolas", 10, "bold"), fg=self.fg_color, bg=self.bg_color
        )
        lbl_sub.pack(anchor="w", pady=(0, 5))

        # 2. CONTAINER CHÍNH CHIA làm 2 CỘT (Điều khiển & Video)
        main_container = tk.Frame(self.root, bg=self.bg_color)
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # CỘT TRÁI: PANEL ĐIỀU KHIỂN & NHẬP IP
        control_panel = tk.LabelFrame(
            main_container, text=" [ TERMINAL INPUT ] ", font=("Consolas", 10, "bold"),
            fg=self.fg_color, bg=self.panel_bg, bd=1, relief=tk.SOLID
        )
        control_panel.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10), pady=2, ipadx=10, ipady=10)

        # Ô Nhập IP
        lbl_ip = tk.Label(control_panel, text="TARGET IP ADDRESS:", font=("Consolas", 10, "bold"),
                          fg=self.fg_color, bg=self.panel_bg)
        lbl_ip.pack(anchor="w", pady=(10, 2))

        self.entry_ip = tk.Entry(control_panel, font=("Consolas", 12, "bold"), bg="#111111",
                                 fg=self.fg_color, insertbackground=self.fg_color,
                                 bd=1, relief=tk.SOLID)
        self.entry_ip.insert(0, "192.168.1.50")
        self.entry_ip.pack(fill=tk.X, ipady=4)

        # Ô Nhập Port
        lbl_port = tk.Label(control_panel, text="PORT (RTSP):", font=("Consolas", 10, "bold"),
                           fg=self.fg_color, bg=self.panel_bg)
        lbl_port.pack(anchor="w", pady=(10, 2))

        self.entry_port = tk.Entry(control_panel, font=("Consolas", 12, "bold"), bg="#111111",
                                   fg=self.fg_color, insertbackground=self.fg_color,
                                   bd=1, relief=tk.SOLID)
        self.entry_port.insert(0, "554")
        self.entry_port.pack(fill=tk.X, ipady=4)

        # Nút Bấm Thực Thi (Execute Button)
        self.btn_connect = tk.Button(
            control_panel, text="[ EXECUTE CONNECT ]", font=("Consolas", 11, "bold"),
            bg="#002200", fg=self.fg_color, activebackground="#005500",
            activeforeground="#FFFFFF", bd=1, relief=tk.SOLID,
            command=self.toggle_connection
        )
        self.btn_connect.pack(fill=tk.X, pady=(20, 10), ipady=6)

        # LOGS HIỂN THỊ ĐÁNH CHỮ
        lbl_log = tk.Label(control_panel, text="CONSOLE OUTPUT:", font=("Consolas", 9, "bold"),
                           fg=self.fg_color, bg=self.panel_bg)
        lbl_log.pack(anchor="w", pady=(10, 2))

        self.log_box = tk.Text(control_panel, width=32, height=12, font=("Consolas", 8),
                               bg="#000000", fg=self.fg_color, bd=1, relief=tk.SOLID)
        self.log_box.pack(fill=tk.BOTH, expand=True)

        # CỘT PHẢI: KHUNG VIDEO CHIẾU TRỰC TIẾP
        viewport_frame = tk.LabelFrame(
            main_container, text=" [ LIVE MONITOR FEED ] ", font=("Consolas", 10, "bold"),
            fg=self.fg_color, bg=self.panel_bg, bd=1, relief=tk.SOLID
        )
        viewport_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, pady=2)

        self.video_label = tk.Label(
            viewport_frame, text="[ NO SIGNAL ]\n\nWaiting for execution command...",
            font=("Consolas", 12), fg="#005500", bg="#000000"
        )
        self.video_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.type_log("[+] System initialized.\n[+] Input Target IP and press EXECUTE.")

    def type_log(self, text):
        """Hiệu ứng đánh chữ từng ký tự vào khung Console Log."""
        def animate():
            self.log_box.insert(tk.END, "\n")
            for char in text:
                self.log_box.insert(tk.END, char)
                self.log_box.see(tk.END)
                time.sleep(0.01)
        threading.Thread(target=animate, daemon=True).start()

    def get_urls(self, ip, port):
        """Danh sách đầy đủ các luồng video RTSP/HTTP bằng IP."""
        return [
            f"rtsp://{ip}:{port}/live/ch0",
            f"rtsp://{ip}:{port}/stream1",
            f"rtsp://{ip}:{port}/h264",
            f"rtsp://{ip}:{port}/Streaming/Channels/101",
            f"rtsp://{ip}:{port}/cam/realmonitor?channel=1&subtype=0",
            f"http://{ip}:8080/video",          # IP Webcam app
            f"http://{ip}/mjpg/video.mjpg"
        ]

    def toggle_connection(self):
        if self.is_running:
            self.stop_stream()
        else:
            self.start_stream()

    def start_stream(self):
        self.is_running = True
        self.btn_connect.config(text="[ TERMINATE ]", bg="#440000", fg="#FF3333")
        threading.Thread(target=self.connect_worker, daemon=True).start()

    def connect_worker(self):
        ip = self.entry_ip.get().strip()
        port = self.entry_port.get().strip()

        urls = self.get_urls(ip, port)
        self.type_log(f"[*] Scanning protocols on {ip}...")

        connected = False
        for url in urls:
            if not self.is_running:
                return

            self.type_log(f"[*] Trying: {url[:32]}...")
            self.cap = cv2.VideoCapture(url)

            if self.cap.isOpened():
                ret, frame = self.cap.read()
                if ret:
                    self.type_log("[+] CONNECTION ESTABLISHED!")
                    connected = True
                    self.play_video(ip)
                    break
                else:
                    self.cap.release()

        if not connected and self.is_running:
            self.type_log("[-] RTSP failed. Trying Snapshot mode...")
            self.try_snapshot(ip)

    def play_video(self, ip):
        while self.is_running and self.cap and self.cap.isOpened():
            ret, frame = self.cap.read()
            if not ret:
                self.type_log("[-] Signal dropped.")
                break

            # Vẽ HUD Hacker Overlay lên hình ảnh
            cv2.putText(frame, f"TARGET: {ip} | STREAM [ONLINE]", (20, 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
            cv2.rectangle(frame, (5, 5), (frame.shape[1]-5, frame.shape[0]-5), (0, 255, 0), 1)

            # Chuyển đổi khung hình sang định dạng hiển thị GUI
            cv2_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(cv2_image)
            
            w = self.video_label.winfo_width()
            h = self.video_label.winfo_height()
            if w > 10 and h > 10:
                img = img.resize((w, h), Image.Resampling.LANCZOS)

            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.config(image=imgtk, text="")
            self.video_label.image = imgtk

        self.stop_stream()

    def try_snapshot(self, ip):
        snapshot_urls = [
            f"http://{ip}:8080/shot.jpg",
            f"http://{ip}/Streaming/Channels/1/picture",
            f"http://{ip}/cgi-bin/snapshot.cgi"
        ]

        for url in snapshot_urls:
            if not self.is_running:
                return
            try:
                resp = requests.get(url, timeout=2)
                if resp.status_code == 200:
                    self.type_log("[+] Snapshot feed hooked!")
                    while self.is_running:
                        img_resp = requests.get(url, timeout=2)
                        img_arr = np.array(bytearray(img_resp.content), dtype=np.uint8)
                        frame = cv2.imdecode(img_arr, -1)
                        if frame is not None:
                            cv2_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                            img = Image.fromarray(cv2_image)
                            w = self.video_label.winfo_width()
                            h = self.video_label.winfo_height()
                            if w > 10 and h > 10:
                                img = img.resize((w, h), Image.Resampling.LANCZOS)
                            imgtk = ImageTk.PhotoImage(image=img)
                            self.video_label.config(image=imgtk, text="")
                            self.video_label.image = imgtk
                    return
            except Exception:
                continue

        self.type_log("[!] ERROR: All payload connections failed.")
        self.stop_stream()

    def stop_stream(self):
        self.is_running = False
        if self.cap:
            self.cap.release()
            self.cap = None
        self.btn_connect.config(text="[ EXECUTE CONNECT ]", bg="#002200", fg=self.fg_color)
        self.video_label.config(image="", text="[ SYSTEM DISCONNECTED ]\n\nFeed terminated.", fg="#FF3333")


if __name__ == "__main__":
    root = tk.Tk()
    app = CyberEyeApp(root)
    root.mainloop()
