import tkinter as tk
import subprocess
import threading
import os
import getpass
import ctypes
import socket

class MiniTerminal(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Caterminal")
        self.geometry("900x500")
        self.configure(bg="#111")

        self.attributes("-alpha", 0.9)

        self.overrideredirect(True)

        self.titlebar = tk.Frame(self, bg="#000", relief="raised", bd=0, height=25)
        self.titlebar.pack(fill="x", side="top")

        self.title_label = tk.Label(self.titlebar, text="Caterminal", fg="White", bg="#000", font=("Segoe UI", 9))
        self.title_label.pack(side="left", padx=10)

        self.close_button = tk.Button(self.titlebar, text="✕", bg="#000", fg="Pink", bd=0, command=self.destroy)
        self.close_button.pack(side="right", padx=5)

        self.titlebar.bind("<B1-Motion>", self.move_window)
        self.titlebar.bind("<Button-1>", self.start_move)



        self.output_box = tk.Text(self, bg="black", fg="pink", insertbackground="white", font=("Monocraft", 9))
        self.output_box.pack(fill="both", expand=True)
        self.output_box.insert("end", "Terminal started.\n")
        self.output_box.config(state="disabled")

        self.username = getpass.getuser()
        self.is_admin = self.check_admin()
        self.cwd = os.getcwd()

        self.prompt = self.get_prompt()
        self.insert_prompt()

        # Tasten binden
        self.output_box.bind("<Return>", self.enter_pressed)
        self.output_box.bind("<Key>", self.key_pressed)

        # Tracken, ab wo Benutzer tippen darf
        self.input_start_index = self.output_box.index("insert")

    def start_move(self, event):
        self._x = event.x
        self._y = event.y
    
    def move_window(self, event):
        x = event.x_root - self._x
        y = event.y_root - self._y
        self.geometry(f"+{x}+{y}")

    def check_admin(self):
        try:
            return ctypes.windll.shell32.IsUserAnAdmin()
        except:
            return False

    def get_prompt(self):
        role = "admin" if self.is_admin else "user"
        return f"{role}@{self.username}> "

    def insert_prompt(self):
        self.output_box.config(state="normal")
        self.prompt = self.get_prompt()
        self.output_box.insert("end", self.prompt)
        self.output_box.see("end")
        self.output_box.mark_set("insert", "end")
        self.input_start_index = self.output_box.index("insert")
        self.output_box.config(state="normal")

    def key_pressed(self, event):
        
        cursor = self.output_box.index("insert")
        if self.output_box.compare(cursor, "<", self.input_start_index):
            self.output_box.mark_set("insert", self.input_start_index)

        if event.keysym == "BackSpace":
            if self.output_box.compare(self.output_box.index("insert"), "<=", self.input_start_index):
                return "Break"
        return None

    def enter_pressed(self, event):
        cmd = self.output_box.get(self.input_start_index, "end-1c").strip()
        self.output_box.insert("end", "\n")
        self.output_box.see("end")
        self.output_box.update()
        threading.Thread(target=self.execute, args=(cmd,), daemon=True).start()
        return "break"

    def execute(self, cmd):
        if cmd.lower().startswith("cd"):
            parts = cmd.split(maxsplit=1)
            if len(parts) == 1:
                self.write_output(self.cwd + "\n")
            else:
                new_dir = parts[1].strip('"')
                try:
                    os.chdir(new_dir)
                    self.cwd = os.getcwd()
                    self.write_output(f"Path changed to {self.cwd}\n")
                except Exception as e:
                    self.write_output(f"Error: {e}\n")
            self.insert_prompt()
            return
        
        elif cmd.lower().startswith("gip"):
            unurl = cmd.split(maxsplit=1)
            url = unurl[1].strip('"')
            try:
                ip = socket.gethostbyname(url)
                self.write_output(ip + "\n")
            except Exception as e:
                self.write_output(e + "\n")
            return


        try:
            process = subprocess.Popen(
                cmd,
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=self.cwd
            )
            for line in process.stdout:
                self.write_output(line)
            for line in process.stderr:
                self.write_output(line)
        except Exception as e:
            self.write_output(f"Error: {e}\n")
        self.insert_prompt()

    def write_output(self, text):
        self.output_box.config(state="normal")
        self.output_box.insert("end", text)
        self.output_box.see("end")
        self.output_box.config(state="normal")
        self.input_start_index = self.output_box.index("insert")

if __name__ == "__main__":
    MiniTerminal().mainloop()
