import tkinter as tk
from tkinter import filedialog, ttk, scrolledtext, messagebox
import threading
import sys
from io import StringIO
import os

from obf import PythonObfuscator

class ObfuscatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Python Obfuscator by MogulCyre")
        self.root.geometry("800x600")
        self.root.configure(bg="#000000")
        
        
        self.obfuscator = PythonObfuscator()
        
        
        self.style = ttk.Style()
        self.style.configure("TFrame", background="#000000")
        self.style.configure("TLabel", background="#000000", foreground="#e0e0e0", font=("Segoe UI", 10))
        self.style.configure("TButton", background="#3c3f41", foreground="#000000", font=("Segoe UI", 10))
        self.style.map("TButton", background=[("active", "#000000")])
        self.style.configure("TCombobox", fieldbackground="#3c3f41", foreground="#000000", selectbackground="#000000")
        self.style.configure("TEntry", fieldbackground="#3c3f41", foreground="#e0e0e0")
        self.style.configure("TProgressbar", background="#4caf50", troughcolor="#3c3f41")
        
        
        self.top_frame = ttk.Frame(root)
        self.top_frame.pack(padx=20, pady=10, fill=tk.X)
        
        self.middle_frame = ttk.Frame(root)
        self.middle_frame.pack(padx=20, pady=10, fill=tk.X)
        
        self.bottom_frame = ttk.Frame(root)
        self.bottom_frame.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)
        
        
        self.input_label = ttk.Label(self.top_frame, text="Input Python File:")
        self.input_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        
        self.input_entry = ttk.Entry(self.top_frame, width=50)
        self.input_entry.grid(row=0, column=1, sticky=tk.EW, padx=(0, 5))
        
        self.browse_button = ttk.Button(self.top_frame, text="Browse", command=self.browse_input)
        self.browse_button.grid(row=0, column=2, padx=(0, 5))
        
        
        self.output_label = ttk.Label(self.top_frame, text="Output File:")
        self.output_label.grid(row=1, column=0, sticky=tk.W, padx=(0, 5), pady=(10, 0))
        
        self.output_entry = ttk.Entry(self.top_frame, width=50)
        self.output_entry.grid(row=1, column=1, sticky=tk.EW, padx=(0, 5), pady=(10, 0))
        
        self.browse_output_button = ttk.Button(self.top_frame, text="Browse", command=self.browse_output)
        self.browse_output_button.grid(row=1, column=2, padx=(0, 5), pady=(10, 0))
        
        
        self.level_label = ttk.Label(self.middle_frame, text="Obfuscation Level:")
        self.level_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 5))
        
        self.level_var = tk.StringVar(value="2")
        self.level_combo = ttk.Combobox(
            self.middle_frame, 
            textvariable=self.level_var,
            values=["1 (Variable Renaming)", "2 (+ String Obfuscation)", "3 (+ Dummy Code)", "4 (Full Obfuscation)"],
            state="readonly",
            width=30
        )
        self.level_combo.grid(row=0, column=1, sticky=tk.W, padx=(0, 5))
        
        
        self.progress_var = tk.DoubleVar()
        self.progress = ttk.Progressbar(
            self.middle_frame, 
            variable=self.progress_var, 
            maximum=100,
            length=300
        )
        self.progress.grid(row=0, column=2, sticky=tk.EW, padx=(10, 0))
        
        
        self.obfuscate_button = ttk.Button(self.middle_frame, text="Obfuscate", command=self.start_obfuscation)
        self.obfuscate_button.grid(row=1, column=0, pady=(15, 0))
        
        self.clear_button = ttk.Button(self.middle_frame, text="Clear Log", command=self.clear_log)
        self.clear_button.grid(row=1, column=1, pady=(15, 0), padx=(5, 0))
        
        
        self.log_label = ttk.Label(self.bottom_frame, text="Output Log:")
        self.log_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.log_area = scrolledtext.ScrolledText(
            self.bottom_frame, 
            bg="#1e1e1e", 
            fg="#e0e0e0", 
            insertbackground="white",
            font=("Consolas", 10)
        )
        self.log_area.pack(fill=tk.BOTH, expand=True)
        self.log_area.configure(state=tk.DISABLED)
        
       
        self.top_frame.columnconfigure(1, weight=1)
        self.middle_frame.columnconfigure(2, weight=1)
        
        
        sys.stdout = TextRedirector(self.log_area, "stdout")
        
    def browse_input(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("Python Files", "*.py"), ("All Files", "*.*")]
        )
        if file_path:
            self.input_entry.delete(0, tk.END)
            self.input_entry.insert(0, file_path)
            
            
            base_name = os.path.basename(file_path)
            if base_name.endswith(".py"):
                output_name = base_name[:-3] + "_obfuscated.py"
                self.output_entry.delete(0, tk.END)
                self.output_entry.insert(0, os.path.join(os.path.dirname(file_path), output_name))
    
    def browse_output(self):
        file_path = filedialog.asksaveasfilename(
            defaultextension=".py",
            filetypes=[("Python Files", "*.py"), ("All Files", "*.*")]
        )
        if file_path:
            self.output_entry.delete(0, tk.END)
            self.output_entry.insert(0, file_path)
    
    def start_obfuscation(self):
        input_file = self.input_entry.get()
        output_file = self.output_entry.get()
        
        
        level_str = self.level_var.get()
        try:
            level = int(level_str.split()[0])
        except (ValueError, IndexError):
            messagebox.showerror("Error", "Invalid obfuscation level selected")
            return
            
        if not input_file:
            messagebox.showerror("Error", "Please select an input file")
            return
            
        if not output_file:
            messagebox.showerror("Error", "Please specify an output file")
            return
            
        if not os.path.exists(input_file):
            messagebox.showerror("Error", f"Input file does not exist:\n{input_file}")
            return
            
        
        self.obfuscate_button.config(state=tk.DISABLED)
        self.browse_button.config(state=tk.DISABLED)
        self.browse_output_button.config(state=tk.DISABLED)
        
        
        self.clear_log()
        
        
        threading.Thread(
            target=self.run_obfuscation, 
            args=(input_file, output_file, level),
            daemon=True
        ).start()
    
    def run_obfuscation(self, input_file, output_file, level):
        try:
           
            for i in range(5):
                self.progress_var.set(i * 20)
                self.root.update_idletasks()
                threading.Event().wait(0.2)
            
          
            print(f"Starting obfuscation of {input_file}...")
            print(f"Using level {level} obfuscation")
            self.obfuscator.obfuscate(input_file, output_file, level)
            print("\nObfuscation completed successfully!")
            print(f"Output saved to: {output_file}")
        except Exception as e:
            print(f"\nError during obfuscation: {str(e)}")
        finally:
            
            self.obfuscate_button.config(state=tk.NORMAL)
            self.browse_button.config(state=tk.NORMAL)
            self.browse_output_button.config(state=tk.NORMAL)
            self.progress_var.set(100)
    
    def clear_log(self):
        self.log_area.config(state=tk.NORMAL)
        self.log_area.delete(1.0, tk.END)
        self.log_area.config(state=tk.DISABLED)

class TextRedirector:
    
    def __init__(self, widget, tag="stdout"):
        self.widget = widget
        self.tag = tag
    
    def write(self, text):
        self.widget.config(state=tk.NORMAL)
        self.widget.insert(tk.END, text, (self.tag,))
        self.widget.see(tk.END)
        self.widget.config(state=tk.DISABLED)
        self.widget.update_idletasks()
    
    def flush(self):
        pass

if __name__ == "__main__":
    root = tk.Tk()
    app = ObfuscatorApp(root)
    root.mainloop()