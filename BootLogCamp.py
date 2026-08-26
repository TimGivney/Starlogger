import tkinter as tk
from tkinter import messagebox
import os
import sys
from database import DatabaseManager
from ui import TaskTrackerApp

def main():
    # Multi-user access control using a lock file
    lock_file = os.path.join(os.path.dirname(os.path.abspath(sys.executable if hasattr(sys, 'frozen') else __file__)), "app.lock")
    
    if os.path.exists(lock_file):
        # Check if the process is actually running (optional, but good for robustness)
        # For simplicity on a NAS, we'll just check if the file exists.
        # A more robust way would be to store the PID and check if it's alive.
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showwarning("Access Denied", "Someone else is using the software. Please try again soon.")
            root.destroy()
            sys.exit(0)
        except:
            sys.exit(0)

    # Create lock file
    try:
        with open(lock_file, "w") as f:
            f.write(str(os.getpid()))
    except Exception as e:
        print(f"Could not create lock file: {e}")

    try:
        # Determine the base path for assets (PyInstaller compatibility)
        if hasattr(sys, '_MEIPASS'):
            base_path = sys._MEIPASS
        else:
            base_path = os.path.abspath(".")

        # Set the database path to be in the same directory as the executable/script
        if hasattr(sys, 'frozen'):
            # Running as a bundled executable
            exe_dir = os.path.dirname(sys.executable)
        else:
            # Running as a script
            exe_dir = os.path.dirname(os.path.abspath(__file__))
            
        db_path = os.path.join(exe_dir, "tasks.db")
        
        # Initialize the database manager
        db_manager = DatabaseManager(db_path)
        
        # Initialize and run the UI
        root = tk.Tk()
        app = TaskTrackerApp(root, db_manager)
        
        def remove_lock():
            if os.path.exists(lock_file):
                try:
                    os.remove(lock_file)
                except Exception:
                    pass

        def on_closing():
            remove_lock()
            root.destroy()
            
        root.protocol("WM_DELETE_WINDOW", on_closing)
        root.mainloop()
        
    except Exception as e:
        if os.path.exists(lock_file):
            try:
                os.remove(lock_file)
            except Exception:
                pass
        # Catch and display any startup errors to prevent "bricking"
        error_msg = f"CRITICAL BOOT ERROR:\n\n{str(e)}\n\nTraceback:\n"
        import traceback
        error_msg += traceback.format_exc()
        
        # Try to show a GUI error if possible, otherwise print to console
        try:
            temp_root = tk.Tk()
            temp_root.withdraw()
            messagebox.showerror("BootLogCamp Failure", error_msg)
            temp_root.destroy()
        except:
            print(error_msg)
        sys.exit(1)

if __name__ == "__main__":
    main()
