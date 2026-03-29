import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import subprocess
import os
import threading
import sys
import queue

class StdoutRedirector:
    def __init__(self, text_widget, text_queue):
        self.text_space = text_widget
        self.text_queue = text_queue

    def write(self, string):
        self.text_queue.put(string)

    def flush(self):
        pass

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("C:S Asset Extractor & Decoder")
        self.geometry("750x650")
        
        # Use a more modern theme if available
        style = ttk.Style(self)
        if "clam" in style.theme_names():
            style.theme_use("clam")
            
        self.crp_file = tk.StringVar()
        self.output_dir = tk.StringVar(value=os.path.join(os.getcwd(), 'Extracted_Assets'))
        self.bin_dir = tk.StringVar(value=os.path.join(os.getcwd(), 'Extracted_Assets'))
        
        self.text_queue = queue.Queue()
        self.build_ui()
        self.after(100, self.process_queue)

    def build_ui(self):
        main_frame = ttk.Frame(self, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # --- Section 1: Extract CRP ---
        crp_lf = ttk.LabelFrame(main_frame, text="1. Extract .crp Package", padding="10")
        crp_lf.pack(fill=tk.X, pady=(0, 10))
        
        # CRP File Row
        crp_row = ttk.Frame(crp_lf)
        crp_row.pack(fill=tk.X, pady=5)
        ttk.Label(crp_row, text=".crp File:", width=15).pack(side=tk.LEFT)
        ttk.Entry(crp_row, textvariable=self.crp_file).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(crp_row, text="Browse...", command=self.browse_crp).pack(side=tk.LEFT)
        
        # Output Row
        out_row = ttk.Frame(crp_lf)
        out_row.pack(fill=tk.X, pady=5)
        ttk.Label(out_row, text="Output Directory:", width=15).pack(side=tk.LEFT)
        ttk.Entry(out_row, textvariable=self.output_dir).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(out_row, text="Browse...", command=self.browse_out).pack(side=tk.LEFT)
        
        ttk.Button(crp_lf, text="Extract Package", command=self.run_extract, width=20).pack(pady=5)

        # --- Section 2: Decode Bin ---
        bin_lf = ttk.LabelFrame(main_frame, text="2. Decode .bin Meshes to .obj", padding="10")
        bin_lf.pack(fill=tk.X, pady=(0, 10))
        
        bin_row = ttk.Frame(bin_lf)
        bin_row.pack(fill=tk.X, pady=5)
        ttk.Label(bin_row, text="Extracted Folder:", width=15).pack(side=tk.LEFT)
        ttk.Entry(bin_row, textvariable=self.bin_dir).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Button(bin_row, text="Browse...", command=self.browse_bin).pack(side=tk.LEFT)
        
        ttk.Button(bin_lf, text="Decode Meshes", command=self.run_decode, width=20).pack(pady=5)
        
        # --- Section 3: Console Output ---
        log_lf = ttk.LabelFrame(main_frame, text="Log Console", padding="10")
        log_lf.pack(fill=tk.BOTH, expand=True)
        
        self.console = tk.Text(log_lf, wrap=tk.WORD, height=15, state=tk.DISABLED, bg="#1e1e1e", fg="#cccccc", font=("Consolas", 9))
        self.console.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(log_lf, command=self.console.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.console.config(yscrollcommand=scrollbar.set)
        
        # Redirect stdout
        sys.stdout = StdoutRedirector(self.console, self.text_queue)
        sys.stderr = sys.stdout

    def browse_crp(self):
        file_path = filedialog.askopenfilename(filetypes=[("Colossal Raw Package", "*.crp"), ("All Files", "*.*")])
        if file_path:
            self.crp_file.set(file_path)

    def browse_out(self):
        dir_path = filedialog.askdirectory()
        if dir_path:
            self.output_dir.set(dir_path)

    def browse_bin(self):
        dir_path = filedialog.askdirectory()
        if dir_path:
            self.bin_dir.set(dir_path)
            
    def process_queue(self):
        while not self.text_queue.empty():
            msg = self.text_queue.get()
            self.console.config(state=tk.NORMAL)
            self.console.insert(tk.END, msg)
            self.console.see(tk.END)
            self.console.config(state=tk.DISABLED)
        self.after(100, self.process_queue)
        
    def _run_subprocess(self, cmd):
        print(f"> Running command: {' '.join(cmd)}\n")
        try:
            # We use subprocess.Popen and read stdout so it feeds directly into the queue
            process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in process.stdout:
                print(line, end='')
            process.wait()
            print(f"> Process finished with return code {process.returncode}\n")
        except Exception as e:
            print(f"> [Error] Failed to execute: {e}\n")

    def run_extract(self):
        if not self.crp_file.get():
            messagebox.showerror("Error", "Please select a .crp file first.")
            return
            
        interpreter = sys.executable
        script_path = os.path.join(os.path.dirname(__file__), "extract_crp.py")
        cmd = [interpreter, script_path, self.crp_file.get(), "--output-dir", self.output_dir.get()]
        threading.Thread(target=self._run_subprocess, args=(cmd,), daemon=True).start()

    def run_decode(self):
        if not self.bin_dir.get():
            messagebox.showerror("Error", "Please select the folder containing .bin files.")
            return

        interpreter = sys.executable
        script_path = os.path.join(os.path.dirname(__file__), "decode_mesh_bin.py")
        cmd = [interpreter, script_path, self.bin_dir.get()]
        threading.Thread(target=self._run_subprocess, args=(cmd,), daemon=True).start()

if __name__ == "__main__":
    app = App()
    app.mainloop()
