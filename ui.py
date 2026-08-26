from tkinter import ttk, messagebox, filedialog
from datetime import datetime, timedelta
import os
import sys
import time
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import pandas as pd
import calendar
import random
import tkinter as tk

# PartsBender Starship Command Palette (v11.3.5)
PB_DEEP_BLUE = "#001A4D"  # Deeper space blue
PB_NEON_CYAN = "#00F2FF"  # Electric cyan
PB_NEON_PINK = "#FF00FF"  # Plasma pink
PB_RICH_PURPLE = "#7000FF" # Warp purple
PB_BRIGHT_RED = "#FF003C"  # Alert red
PB_VIBRANT_GREEN = "#00FF66" # Power green
PB_GOLD = "#FFD700"
PB_OFF_WHITE = "#E0E0E0"
PB_SOFT_BLUE = "#A0C4FF"
PB_GRAY = "#404040"

class TaskTrackerApp:
    def __init__(self, root, db_manager):
        self.root = root
        self.db = db_manager
        self.root.title("PARTSBENDER // MISSION CALENDAR v11.3.7")
        self.root.geometry("1300x950")
        self.root.configure(bg=PB_DEEP_BLUE)
        
        self.threshold = float(self.db.get_setting('compliance_threshold', '7.5'))
        self.is_minimized = False
        self.yoshi_click_count = 0
        self.last_yoshi_click_time = 0
        self.active_bubbles = []
        self.bubble_positions = [] 
        self.is_command_unlocked = False
        
        def resource_path(relative_path):
            try:
                base_path = sys._MEIPASS
            except Exception:
                base_path = os.path.abspath(".")
            return os.path.join(base_path, relative_path)
            
        self.logo_path = resource_path("logo.png")
        self.yoshi_path = resource_path("yoshi.png")
        self.ibex_path = resource_path("ibex.png")
        
        self.style = ttk.Style()
        self.apply_starship_styles()
        
        self.setup_ui()
        self.refresh_all()
        
        self.root.bind("<Unmap>", self.on_minimize)
        self.root.bind("<Map>", self.on_restore)

    def apply_starship_styles(self):
        self.style.theme_use('clam')
        self.style.configure("TNotebook", background=PB_DEEP_BLUE, borderwidth=0)
        self.style.configure("TNotebook.Tab", background=PB_GRAY, foreground="white", 
                            font=("Helvetica", 14, "bold"), padding=[25, 12])
        self.style.map("TNotebook.Tab", background=[("selected", PB_RICH_PURPLE)], foreground=[("selected", PB_NEON_CYAN)])
        
        self.style.configure("Treeview", background="#000B1E", fieldbackground="#000B1E", foreground=PB_NEON_CYAN, font=("Helvetica", 12))
        self.style.configure("Treeview.Heading", background=PB_DEEP_BLUE, foreground="white", font=("Helvetica", 13, "bold"))
        
        self.style.configure("Vertical.TScrollbar", gripcount=0, background=PB_GRAY, darkcolor=PB_DEEP_BLUE, lightcolor=PB_GRAY, bordercolor=PB_DEEP_BLUE, arrowcolor=PB_NEON_CYAN)

    def setup_ui(self):
        self.main_container = tk.Frame(self.root, bg=PB_DEEP_BLUE)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # Header
        self.header = tk.Frame(self.main_container, bg=PB_DEEP_BLUE, height=140, bd=2, relief=tk.RIDGE)
        self.header.pack(fill=tk.X, padx=5, pady=5)
        self.header.pack_propagate(False)

        try:
            logo_img = Image.open(self.logo_path).resize((110, 110), Image.LANCZOS)
            self.logo_tk = ImageTk.PhotoImage(logo_img)
            tk.Label(self.header, image=self.logo_tk, bg=PB_DEEP_BLUE).pack(side=tk.LEFT, padx=30)
        except:
            pass

        title_frame = tk.Frame(self.header, bg=PB_DEEP_BLUE)
        title_frame.pack(side=tk.LEFT, pady=20)
        
        tk.Label(title_frame, text="PARTSBENDER MISSION CONTROL", font=("Helvetica", 32, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN).pack(anchor=tk.W)
        tk.Label(title_frame, text="CALENDAR COMPLIANCE // MANUAL LOGGING ENABLED", font=("Helvetica", 14, "bold"), bg=PB_DEEP_BLUE, fg=PB_VIBRANT_GREEN).pack(anchor=tk.W)

        # Tabs
        self.notebook = ttk.Notebook(self.main_container)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.dashboard_tab = tk.Frame(self.notebook, bg=PB_DEEP_BLUE)
        self.calendar_tab = tk.Frame(self.notebook, bg=PB_DEEP_BLUE)
        self.stats_tab = tk.Frame(self.notebook, bg=PB_DEEP_BLUE)
        self.history_tab = tk.Frame(self.notebook, bg=PB_DEEP_BLUE)
        self.management_tab = tk.Frame(self.notebook, bg=PB_DEEP_BLUE)
        self.about_tab = tk.Frame(self.notebook, bg=PB_DEEP_BLUE)

        self.notebook.add(self.dashboard_tab, text="🚀 DASHBOARD")
        self.notebook.add(self.calendar_tab, text="📅 CALENDAR")
        self.notebook.add(self.stats_tab, text="📊 ANALYTICS")
        self.notebook.add(self.history_tab, text="📜 LOG FILES")
        self.notebook.add(self.management_tab, text="⚙️ COMMAND")
        self.notebook.add(self.about_tab, text="ℹ️ ABOUT")

        self.setup_dashboard()
        self.setup_calendar()
        self.setup_stats()
        self.setup_history()
        self.setup_management()
        self.setup_about()

        # Footer
        self.footer = tk.Frame(self.main_container, bg=PB_DEEP_BLUE, height=50, bd=1, relief=tk.SUNKEN)
        self.footer.pack(fill=tk.X, side=tk.BOTTOM)
        self.footer.pack_propagate(False)
        tk.Label(self.footer, text="PARTSBENDER OS v11.3.7 // MISSION CALENDAR EDITION", font=("Helvetica", 11, "bold"), bg=PB_DEEP_BLUE, fg=PB_SOFT_BLUE).pack(side=tk.LEFT, padx=20, pady=12)

        # Yoshi Button
        self.yoshi_btn = tk.Button(self.footer, text="🗿", font=("Helvetica", 18), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN, bd=0, activebackground=PB_RICH_PURPLE, command=self.trigger_yoshi)
        self.yoshi_btn.pack(side=tk.RIGHT, padx=30)

    def setup_dashboard(self):
        self.dash_container = tk.Frame(self.dashboard_tab, bg=PB_DEEP_BLUE)
        self.dash_container.pack(fill=tk.BOTH, expand=True, padx=50, pady=50)
        tk.Label(self.dash_container, text="QUICK MISSION LOGGING", font=("Helvetica", 24, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN).pack(pady=30)
        
        btn_frame = tk.Frame(self.dash_container, bg=PB_DEEP_BLUE)
        btn_frame.pack(pady=20)
        
        self.log_btn = tk.Button(btn_frame, text="⚡ INITIATE NEW LOG ⚡", font=("Helvetica", 20, "bold"), 
                                bg=PB_RICH_PURPLE, fg="white", height=3, width=30, 
                                bd=5, relief=tk.RAISED, activebackground=PB_NEON_PINK,
                                command=self.manual_log_dialog)
        self.log_btn.pack(pady=20)
        
        sync_frame = tk.Frame(self.dash_container, bg=PB_DEEP_BLUE)
        sync_frame.pack(pady=40)
        tk.Button(sync_frame, text="EXPORT EXCEL DATA", font=("Helvetica", 14, "bold"), bg=PB_GOLD, fg="black", height=2, width=22, command=self.export_csv).pack(side=tk.LEFT, padx=20)
        tk.Button(sync_frame, text="IMPORT EXCEL DATA", font=("Helvetica", 14, "bold"), bg=PB_NEON_CYAN, fg="black", height=2, width=22, command=self.import_csv).pack(side=tk.LEFT, padx=20)
        self.status_label = tk.Label(self.dash_container, text="SYSTEM STATUS: READY FOR INPUT", font=("Helvetica", 14, "bold"), bg=PB_DEEP_BLUE, fg=PB_VIBRANT_GREEN)
        self.status_label.pack(side=tk.BOTTOM, pady=50)
        self.animate_status()

    def animate_status(self):
        current_text = self.status_label.cget("text")
        if "..." in current_text:
            self.status_label.config(text=current_text.replace("...", ""))
        else:
            self.status_label.config(text=current_text + ".")
        self.root.after(1000, self.animate_status)

    def setup_calendar(self):
        self.cal_container = tk.Frame(self.calendar_tab, bg=PB_DEEP_BLUE)
        self.cal_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        
        top_frame = tk.Frame(self.cal_container, bg=PB_DEEP_BLUE)
        top_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(top_frame, text="SELECT CREW MEMBER:", font=("Helvetica", 14, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN).pack(side=tk.LEFT, padx=10)
        self.cal_user_var = tk.StringVar()
        self.cal_user_combo = ttk.Combobox(top_frame, textvariable=self.cal_user_var, font=("Helvetica", 14), state="readonly")
        self.cal_user_combo.pack(side=tk.LEFT, padx=10)
        self.cal_user_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_calendar())
        
        tk.Button(top_frame, text="🏠 HOME", font=("Helvetica", 12, "bold"), bg=PB_RICH_PURPLE, fg="white", command=self.go_home).pack(side=tk.RIGHT, padx=20)
        
        self.cal_display_area = tk.Frame(self.cal_container, bg=PB_DEEP_BLUE)
        self.cal_display_area.pack(fill=tk.BOTH, expand=True, pady=10)
        
        self.current_cal_date = datetime.now()
        self.refresh_calendar()

    def go_home(self):
        self.current_cal_date = datetime.now()
        self.refresh_calendar()

    def refresh_calendar(self):
        for widget in self.cal_display_area.winfo_children():
            widget.destroy()
            
        user = self.cal_user_var.get()
        if not user:
            tk.Label(self.cal_display_area, text="PLEASE SELECT A CREW MEMBER TO VIEW MISSION COMPLIANCE", font=("Helvetica", 16, "bold"), bg=PB_DEEP_BLUE, fg=PB_SOFT_BLUE).pack(expand=True)
            return
            
        year, month = self.current_cal_date.year, self.current_cal_date.month
        
        nav_frame = tk.Frame(self.cal_display_area, bg=PB_DEEP_BLUE)
        nav_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(nav_frame, text="<< PREV", font=("Helvetica", 12, "bold"), bg=PB_GRAY, fg="white", width=12, command=self.prev_month).pack(side=tk.LEFT, padx=20)
        tk.Label(nav_frame, text=f"{calendar.month_name[month].upper()} {year}", font=("Helvetica", 24, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN).pack(side=tk.LEFT, expand=True)
        tk.Button(nav_frame, text="NEXT >>", font=("Helvetica", 12, "bold"), bg=PB_GRAY, fg="white", width=12, command=self.next_month).pack(side=tk.RIGHT, padx=20)
        
        grid_container = tk.Frame(self.cal_display_area, bg=PB_DEEP_BLUE)
        grid_container.pack(pady=10, fill=tk.BOTH, expand=True)
        
        for i in range(7):
            grid_container.grid_columnconfigure(i, weight=1)

        days = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
        for i, day_name in enumerate(days):
            tk.Label(grid_container, text=day_name, font=("Helvetica", 14, "bold"), bg=PB_DEEP_BLUE, fg=PB_SOFT_BLUE).grid(row=0, column=i, sticky="nsew", padx=2, pady=5)

        cal = calendar.monthcalendar(year, month)
        daily_totals = self.db.get_daily_totals_for_user(user, year, month)
        
        for r, week in enumerate(cal):
            grid_container.grid_rowconfigure(r+1, weight=1)
            for c, day in enumerate(week):
                if day == 0:
                    tk.Frame(grid_container, bg=PB_DEEP_BLUE).grid(row=r+1, column=c, sticky="nsew", padx=2, pady=2)
                else:
                    is_weekend = c >= 5
                    date_str = f"{year}-{month:02d}-{day:02d}"
                    hours = daily_totals.get(date_str, 0)
                    
                    # High-Contrast Palette Refinement
                    if is_weekend:
                        bg_color = "#121212" # Darker charcoal
                        fg_color = PB_SOFT_BLUE
                        border_color = "#333333"
                    elif hours >= self.threshold:
                        bg_color = "#004D1A" # Richer green
                        fg_color = PB_VIBRANT_GREEN
                        border_color = PB_VIBRANT_GREEN
                    elif hours > 0:
                        bg_color = "#4D3300" # Richer gold/amber
                        fg_color = PB_GOLD
                        border_color = PB_GOLD
                    else:
                        bg_color = "#1A1A1A" # Slate gray
                        fg_color = "#888888"
                        border_color = "#444444"
                    
                    day_box = tk.Frame(grid_container, bg=bg_color, bd=2, relief=tk.RIDGE, highlightbackground=border_color, highlightthickness=1)
                    day_box.grid(row=r+1, column=c, sticky="nsew", padx=2, pady=2)
                    
                    tk.Label(day_box, text=str(day), font=("Helvetica", 12, "bold"), bg=bg_color, fg=fg_color).pack(anchor=tk.NW, padx=8, pady=5)
                    if not is_weekend:
                        tk.Label(day_box, text=f"{hours:.1f}h", font=("Helvetica", 20, "bold"), bg=bg_color, fg=fg_color).pack(expand=True)
                    else:
                        tk.Label(day_box, text="OFF", font=("Helvetica", 12, "italic"), bg=bg_color, fg=fg_color).pack(expand=True)
                    
                    # Hover Intel Tooltips
                    day_box.bind("<Enter>", lambda e, d=date_str, u=user: self.show_intel_tooltip(e, u, d))
                    day_box.bind("<Leave>", lambda e: self.hide_intel_tooltip())

    def show_intel_tooltip(self, event, user, date_str):
        self.hide_intel_tooltip()
        logs = self.db.get_daily_logs_for_user(user, date_str)
        if not logs: return
        
        self.tooltip = tk.Toplevel(self.root)
        self.tooltip.overrideredirect(True)
        self.tooltip.attributes("-topmost", True)
        self.tooltip.configure(bg=PB_NEON_CYAN)
        
        inner = tk.Frame(self.tooltip, bg="#000B1E", padx=10, pady=10)
        inner.pack(padx=1, pady=1)
        
        tk.Label(inner, text=f"MISSION INTEL: {date_str}", font=("Helvetica", 10, "bold"), bg="#000B1E", fg=PB_NEON_CYAN).pack(anchor=tk.W, pady=(0, 5))
        
        for proj, task, hours in logs:
            row = tk.Frame(inner, bg="#000B1E")
            row.pack(fill=tk.X, pady=2)
            tk.Label(row, text=f"[{proj}]", font=("Helvetica", 9, "bold"), bg="#000B1E", fg=PB_GOLD).pack(side=tk.LEFT)
            tk.Label(row, text=f" {task[:30]}...", font=("Helvetica", 9), bg="#000B1E", fg="white").pack(side=tk.LEFT)
            tk.Label(row, text=f" ({hours}h)", font=("Helvetica", 9, "bold"), bg="#000B1E", fg=PB_VIBRANT_GREEN).pack(side=tk.RIGHT)
            
        self.tooltip.geometry(f"+{event.x_root + 20}+{event.y_root + 10}")

    def hide_intel_tooltip(self):
        if hasattr(self, 'tooltip'):
            self.tooltip.destroy()
            del self.tooltip

    def show_chart_tooltip(self, event, project, hours, timeframe):
        self.hide_chart_tooltip()
        self.chart_tooltip = tk.Toplevel(self.root)
        self.chart_tooltip.overrideredirect(True)
        self.chart_tooltip.attributes("-topmost", True)
        self.chart_tooltip.configure(bg=PB_NEON_PINK)
        
        inner = tk.Frame(self.chart_tooltip, bg="#000B1E", padx=15, pady=10)
        inner.pack(padx=1, pady=1)
        
        tk.Label(inner, text=f"ANALYTICS INTEL: {timeframe}", font=("Helvetica", 10, "bold"), bg="#000B1E", fg=PB_NEON_PINK).pack(anchor=tk.W)
        tk.Label(inner, text=f"PROJECT: {project}", font=("Helvetica", 12, "bold"), bg="#000B1E", fg="white").pack(anchor=tk.W, pady=(5, 0))
        tk.Label(inner, text=f"TOTAL TIME: {hours:.1f} HOURS", font=("Helvetica", 12, "bold"), bg="#000B1E", fg=PB_VIBRANT_GREEN).pack(anchor=tk.W)
        
        # Position near mouse
        self.chart_tooltip.geometry(f"+{self.root.winfo_pointerx() + 20}+{self.root.winfo_pointery() + 10}")

    def hide_chart_tooltip(self):
        if hasattr(self, 'chart_tooltip'):
            self.chart_tooltip.destroy()
            del self.chart_tooltip

    def prev_month(self):
        first_of_current = self.current_cal_date.replace(day=1)
        self.current_cal_date = first_of_current - timedelta(days=1)
        self.refresh_calendar()

    def next_month(self):
        if self.current_cal_date.month == 12:
            self.current_cal_date = self.current_cal_date.replace(year=self.current_cal_date.year + 1, month=1)
        else:
            self.current_cal_date = self.current_cal_date.replace(month=self.current_cal_date.month + 1)
        self.refresh_calendar()

    def setup_stats(self):
        self.stats_container = tk.Frame(self.stats_tab, bg=PB_DEEP_BLUE)
        self.stats_container.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        tk.Label(self.stats_container, text="MISSION DISTRIBUTION ANALYTICS", font=("Helvetica", 20, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN).pack(pady=15)
        
        selector_frame = tk.Frame(self.stats_container, bg=PB_DEEP_BLUE)
        selector_frame.pack(fill=tk.X, pady=10)
        tk.Label(selector_frame, text="SELECT WEEK FOR ANALYSIS:", font=("Helvetica", 12, "bold"), bg=PB_DEEP_BLUE, fg=PB_SOFT_BLUE).pack(side=tk.LEFT, padx=10)
        self.week_var = tk.StringVar()
        self.week_combo = ttk.Combobox(selector_frame, textvariable=self.week_var, font=("Helvetica", 12), state="readonly")
        self.week_combo.pack(side=tk.LEFT, padx=10)
        self.week_combo.bind("<<ComboboxSelected>>", lambda e: self.refresh_stats())
        
        self.canvas_frame = tk.Frame(self.stats_container, bg=PB_DEEP_BLUE)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True)
        self.stats_canvas = tk.Canvas(self.canvas_frame, bg=PB_DEEP_BLUE, highlightthickness=0)
        self.scrollbar = ttk.Scrollbar(self.canvas_frame, orient="vertical", command=self.stats_canvas.yview)
        self.scrollable_frame = tk.Frame(self.stats_canvas, bg=PB_DEEP_BLUE)
        self.scrollable_frame.bind("<Configure>", lambda e: self.stats_canvas.configure(scrollregion=self.stats_canvas.bbox("all")))
        self.stats_canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.stats_canvas.configure(yscrollcommand=self.scrollbar.set)
        self.stats_canvas.pack(side="left", fill="both", expand=True)
        self.scrollbar.pack(side="right", fill="y")

    def refresh_stats(self):
        for widget in self.scrollable_frame.winfo_children(): widget.destroy()
        weeks = self.db.get_available_weeks()
        self.week_combo['values'] = weeks
        if not self.week_var.get() and weeks: self.week_var.set(weeks[0])
        all_time_data = self.db.get_all_time_stats()
        prev_week_data = self.db.get_previous_week_stats()
        this_week_data = self.db.get_this_week_stats(0)
        stats_grid = tk.Frame(self.scrollable_frame, bg=PB_DEEP_BLUE)
        stats_grid.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        def create_pie(parent, title, data, color_theme):
            frame = tk.Frame(parent, bg="#000B1E", bd=2, relief=tk.GROOVE)
            frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10)
            tk.Label(frame, text=title, font=("Helvetica", 14, "bold"), bg="#000B1E", fg=color_theme).pack(pady=10)
            if data:
                fig, ax = plt.subplots(figsize=(4, 4), facecolor="#000B1E")
                projects, hours = [d[0] for d in data], [d[1] for d in data]
                colors = [PB_NEON_CYAN, PB_NEON_PINK, PB_RICH_PURPLE, PB_GOLD, PB_VIBRANT_GREEN, PB_BRIGHT_RED]
                
                wedges, texts, autotexts = ax.pie(hours, labels=projects, autopct='%1.1f%%', 
                                               startangle=140, colors=colors, 
                                               textprops={'color':"w", 'fontsize':8})
                ax.axis('equal')
                
                canvas_widget = FigureCanvasTkAgg(fig, master=frame)
                canvas_widget.draw()
                widget = canvas_widget.get_tk_widget()
                widget.pack(fill=tk.BOTH, expand=True)
                
                # Hover Intel for Pie Charts
                def on_hover(event):
                    if event.inaxes == ax:
                        for i, wedge in enumerate(wedges):
                            cont, ind = wedge.contains(event)
                            if cont:
                                self.show_chart_tooltip(event, projects[i], hours[i], title)
                                return
                    self.hide_chart_tooltip()

                canvas_widget.mpl_connect("motion_notify_event", on_hover)
                plt.close(fig)
            else: tk.Label(frame, text="NO DATA RECORDED", bg="#000B1E", fg="white").pack(expand=True)

        create_pie(stats_grid, "PREVIOUS WEEK", prev_week_data, PB_NEON_PINK)
        create_pie(stats_grid, "THIS WEEK", this_week_data, PB_VIBRANT_GREEN)
        create_pie(stats_grid, "ALL-TIME DATA", all_time_data, PB_NEON_CYAN)

    def setup_history(self):
        self.history_frame = tk.Frame(self.history_tab, bg=PB_DEEP_BLUE)
        self.history_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=30)
        columns = ("ID", "Date", "User", "Project", "Task", "Hours")
        self.tree = ttk.Treeview(self.history_frame, columns=columns, show="headings", height=20)
        for col in columns:
            self.tree.heading(col, text=col.upper())
            self.tree.column(col, width=180, anchor="center")
        self.tree.pack(fill=tk.BOTH, expand=True)
        btn_frame = tk.Frame(self.history_frame, bg=PB_DEEP_BLUE)
        btn_frame.pack(fill=tk.X, pady=20)
        tk.Button(btn_frame, text="PURGE SELECTED LOG", font=("Helvetica", 12, "bold"), bg=PB_BRIGHT_RED, fg="white", command=self.delete_entry).pack(side=tk.RIGHT)

    def setup_management(self):
        self.mgmt_container = tk.Frame(self.management_tab, bg=PB_DEEP_BLUE)
        self.mgmt_container.pack(fill=tk.BOTH, expand=True, padx=40, pady=40)
        self.lock_frame = tk.Frame(self.mgmt_container, bg=PB_DEEP_BLUE)
        self.lock_frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        tk.Label(self.lock_frame, text="🔒 COMMAND ACCESS RESTRICTED", font=("Helvetica", 24, "bold"), bg=PB_DEEP_BLUE, fg=PB_BRIGHT_RED).pack(pady=100)
        tk.Label(self.lock_frame, text="ENTER AUTHORIZATION CODE:", font=("Helvetica", 14), bg=PB_DEEP_BLUE, fg="white").pack(pady=10)
        self.pass_entry = tk.Entry(self.lock_frame, font=("Helvetica", 24), show="*", width=10, justify="center")
        self.pass_entry.pack(pady=20)
        self.pass_entry.bind("<Return>", lambda e: self.check_passcode())
        tk.Button(self.lock_frame, text="AUTHORIZE", font=("Helvetica", 14, "bold"), bg=PB_RICH_PURPLE, fg="white", width=20, command=self.check_passcode).pack(pady=20)
        self.mgmt_content = tk.Frame(self.mgmt_container, bg=PB_DEEP_BLUE)
        user_frame = tk.LabelFrame(self.mgmt_content, text="CREW ROSTER MANAGEMENT", font=("Helvetica", 16, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN, bd=2)
        user_frame.pack(fill=tk.X, pady=20)
        tk.Label(user_frame, text="NEW CREW MEMBER NAME:", font=("Helvetica", 12), bg=PB_DEEP_BLUE, fg="white").pack(side=tk.LEFT, padx=20, pady=20)
        self.new_user_entry = tk.Entry(user_frame, font=("Helvetica", 14), width=20)
        self.new_user_entry.pack(side=tk.LEFT, padx=10)
        tk.Button(user_frame, text="ADD TO ROSTER", font=("Helvetica", 12, "bold"), bg=PB_VIBRANT_GREEN, command=self.add_user).pack(side=tk.LEFT, padx=20)
        task_frame = tk.LabelFrame(self.mgmt_content, text="MISSION TYPE PRESETS", font=("Helvetica", 16, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN, bd=2)
        task_frame.pack(fill=tk.X, pady=20)
        tk.Label(task_frame, text="NEW MISSION TYPE:", font=("Helvetica", 12), bg=PB_DEEP_BLUE, fg="white").pack(side=tk.LEFT, padx=20, pady=20)
        self.new_task_entry = tk.Entry(task_frame, font=("Helvetica", 14), width=20)
        self.new_task_entry.pack(side=tk.LEFT, padx=10)
        tk.Button(task_frame, text="REGISTER MISSION", font=("Helvetica", 12, "bold"), bg=PB_NEON_CYAN, command=self.add_preset_task).pack(side=tk.LEFT, padx=20)
        settings_frame = tk.LabelFrame(self.mgmt_content, text="SYSTEM PARAMETERS", font=("Helvetica", 16, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN, bd=2)
        settings_frame.pack(fill=tk.X, pady=20)
        tk.Label(settings_frame, text="COMPLIANCE THRESHOLD (HOURS):", font=("Helvetica", 12), bg=PB_DEEP_BLUE, fg="white").pack(side=tk.LEFT, padx=20, pady=20)
        self.threshold_entry = tk.Entry(settings_frame, font=("Helvetica", 14), width=10)
        self.threshold_entry.insert(0, str(self.threshold))
        self.threshold_entry.pack(side=tk.LEFT, padx=10)
        tk.Button(settings_frame, text="UPDATE CORE", font=("Helvetica", 12, "bold"), bg=PB_RICH_PURPLE, fg="white", command=self.save_settings).pack(side=tk.LEFT, padx=20)

    def check_passcode(self):
        if self.pass_entry.get() == "9646":
            self.is_command_unlocked = True
            self.lock_frame.destroy()
            self.mgmt_content.pack(fill=tk.BOTH, expand=True)
        else:
            messagebox.showerror("ACCESS DENIED", "INVALID AUTHORIZATION CODE.")
            self.pass_entry.delete(0, tk.END)

    def setup_about(self):
        about_container = tk.Frame(self.about_tab, bg=PB_DEEP_BLUE)
        about_container.pack(fill=tk.BOTH, expand=True, padx=50, pady=50)
        tk.Label(about_container, text="COMMANDER'S LOG // SYSTEM ORIGIN", font=("Helvetica", 24, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN).pack(pady=20)
        info_frame = tk.Frame(about_container, bg="#000B1E", bd=3, relief=tk.RIDGE)
        info_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        details = [("CREATOR", "PARTSBENDER"), ("COMMISSION DATE", "APRIL 01, 2026"), ("VERSION", "11.3.7 MISSION CALENDAR"), ("STATUS", "OPEN SOURCE"), ("LICENSE", "THE UNLICENSE (PUBLIC DOMAIN)"), ("PURPOSE", "ULTIMATE TASK TRACKING & TEAM SYNC")]
        for label, value in details:
            row = tk.Frame(info_frame, bg="#000B1E")
            row.pack(fill=tk.X, padx=40, pady=15)
            tk.Label(row, text=f"{label}:", font=("Helvetica", 16, "bold"), bg="#000B1E", fg=PB_NEON_CYAN, width=20, anchor="w").pack(side=tk.LEFT)
            tk.Label(row, text=value, font=("Helvetica", 16), bg="#000B1E", fg="white", anchor="w").pack(side=tk.LEFT)
        motto = "\"Trust the hull. Commit to the mission. Innovate the way. Connection is our lifeline; humility is our shield. Among the stars, we adapt and accelerate. Onward Star-Tenders!\""
        tk.Label(about_container, text=motto, font=("Helvetica", 14, "italic"), bg=PB_DEEP_BLUE, fg=PB_VIBRANT_GREEN, wraplength=1000).pack(pady=30)
        tk.Label(about_container, text="ENGAGE. TRACK. CONQUER.", font=("Helvetica", 18, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_PINK).pack()

    def refresh_all(self):
        self.refresh_history()
        self.refresh_stats()
        self.refresh_calendar()
        users = self.db.get_users()
        self.cal_user_combo['values'] = users

    def refresh_history(self):
        for i in self.tree.get_children(): self.tree.delete(i)
        entries = self.db.get_all_entries()
        for entry in entries: self.tree.insert("", tk.END, values=entry)

    def manual_log_dialog(self):
        if hasattr(self, 'active_log_dialog') and self.active_log_dialog.winfo_exists():
            self.active_log_dialog.lift()
            return

        self.active_log_dialog = tk.Toplevel(self.root)
        dialog = self.active_log_dialog
        dialog.title("MANUAL MISSION LOG")
        dialog.geometry("500x650")
        dialog.configure(bg=PB_DEEP_BLUE)
        dialog.attributes("-topmost", True)
        
        # Center dialog over the button
        btn_x = self.log_btn.winfo_rootx()
        btn_y = self.log_btn.winfo_rooty()
        btn_w = self.log_btn.winfo_width()
        btn_h = self.log_btn.winfo_height()
        dialog_x = btn_x + (btn_w // 2) - 250
        dialog_y = btn_y + (btn_h // 2) - 325
        dialog.geometry(f"+{max(0, dialog_x)}+{max(0, dialog_y)}")

        users = self.db.get_users()
        presets = self.db.get_preset_tasks()

        tk.Label(dialog, text="CREW MEMBER:", bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN, font=("Helvetica", 12, "bold")).pack(pady=8)
        user_var = tk.StringVar()
        user_combo = ttk.Combobox(dialog, textvariable=user_var, values=users, font=("Helvetica", 14), state="readonly")
        user_combo.pack(pady=5)

        tk.Label(dialog, text="PROJECT:", bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN, font=("Helvetica", 12, "bold")).pack(pady=8)
        project_var = tk.StringVar()
        project_combo = ttk.Combobox(dialog, textvariable=project_var, values=presets, font=("Helvetica", 14))
        project_combo.pack(pady=5)

        tk.Label(dialog, text="TASK DESCRIPTION:", bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN, font=("Helvetica", 12, "bold")).pack(pady=8)
        task_entry = tk.Entry(dialog, font=("Helvetica", 14), width=35)
        task_entry.pack(pady=5)

        tk.Label(dialog, text="HOURS:", bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN, font=("Helvetica", 12, "bold")).pack(pady=8)
        hours_entry = tk.Entry(dialog, font=("Helvetica", 14), width=35)
        hours_entry.pack(pady=5)

        tk.Label(dialog, text="DATE (YYYY-MM-DD):", bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN, font=("Helvetica", 12, "bold")).pack(pady=8)
        date_entry = tk.Entry(dialog, font=("Helvetica", 14), width=35)
        date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        date_entry.pack(pady=5)
        
        def save():
            user = user_var.get().strip()
            project = project_var.get().strip()
            task = task_entry.get().strip()
            hours_str = hours_entry.get().strip()
            date_str = date_entry.get().strip()

            if not user:
                messagebox.showerror("VALIDATION ERROR", "Please select a crew member.")
                return
            if not project:
                messagebox.showerror("VALIDATION ERROR", "Please select or specify a project.")
                return
            try:
                hours_val = float(hours_str)
                if hours_val <= 0:
                    messagebox.showerror("VALIDATION ERROR", "Hours must be greater than zero.")
                    return
            except ValueError:
                messagebox.showerror("VALIDATION ERROR", "Hours must be a valid numeric value.")
                return
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("VALIDATION ERROR", "Date must be in YYYY-MM-DD format.")
                return

            try:
                self.db.add_entry(date_str, user, project, task, hours_val)
                self.refresh_all()
                dialog.destroy()
                self.show_success_animation()
            except Exception as e:
                messagebox.showerror("SYSTEM ERROR", f"INVALID DATA: {e}")

        tk.Button(dialog, text="COMMIT TO LOG", bg=PB_RICH_PURPLE, fg="white", font=("Helvetica", 14, "bold"), command=save).pack(pady=30)

    def show_success_animation(self):
        success_win = tk.Toplevel(self.root)
        success_win.overrideredirect(True)
        success_win.attributes("-topmost", True)
        
        # Double the size: 1200x400
        sw, sh = self.root.winfo_screenwidth(), self.root.winfo_screenheight()
        win_w, win_h = 1200, 400
        x = (sw // 2) - (win_w // 2)
        y = (sh // 2) - (win_h // 2)
        success_win.geometry(f"{win_w}x{win_h}+{x}+{y}")
        
        # Ultra-Cool Success Feedback: Multi-layered neon glow
        success_win.configure(bg=PB_NEON_CYAN) 
        outer_glow = tk.Frame(success_win, bg=PB_VIBRANT_GREEN)
        outer_glow.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        inner_frame = tk.Frame(outer_glow, bg="#000B1E", bd=0)
        inner_frame.pack(fill=tk.BOTH, expand=True, padx=8, pady=8)
        
        canvas = tk.Canvas(inner_frame, bg="#000B1E", highlightthickness=0)
        canvas.pack(fill=tk.BOTH, expand=True)
        
        # Animated elements
        main_text = canvas.create_text(600, 160, text="🚀 MISSION LOGGED SUCCESSFULLY!", font=("Helvetica", 48, "bold"), fill=PB_VIBRANT_GREEN)
        sub_text = canvas.create_text(600, 260, text="DATA TRANSMITTED TO STARFLEET MISSION CONTROL // SYNC COMPLETE", font=("Helvetica", 18, "bold"), fill=PB_NEON_CYAN)
        
        # Cool pulsing effect
        def pulse(step):
            if not success_win.winfo_exists(): return
            colors = [PB_VIBRANT_GREEN, PB_NEON_CYAN, PB_NEON_PINK, PB_GOLD]
            canvas.itemconfig(main_text, fill=colors[step % len(colors)])
            success_win.configure(bg=colors[(step+1) % len(colors)])
            if step < 20:
                self.root.after(100, lambda: pulse(step + 1))

        def fade_out(alpha):
            if not success_win.winfo_exists(): return
            if alpha > 0:
                success_win.attributes("-alpha", alpha)
                self.root.after(40, lambda: fade_out(alpha - 0.04))
            else:
                success_win.destroy()
        
        pulse(0)
        self.root.after(2500, lambda: fade_out(1.0))

    def add_user(self):
        name = self.new_user_entry.get()
        if name and self.db.add_user(name): messagebox.showinfo("SUCCESS", f"CREW MEMBER {name} REGISTERED."); self.new_user_entry.delete(0, tk.END); self.refresh_all()
        else: messagebox.showerror("ERROR", "REGISTRATION FAILED.")

    def add_preset_task(self):
        name = self.new_task_entry.get()
        if name and self.db.add_preset_task(name): messagebox.showinfo("SUCCESS", f"MISSION TYPE {name} REGISTERED."); self.new_task_entry.delete(0, tk.END); self.refresh_all()
        else: messagebox.showerror("ERROR", "REGISTRATION FAILED.")

    def delete_entry(self):
        selected = self.tree.selection()
        if selected and messagebox.askyesno("CONFIRM", "PURGE SELECTED LOG ENTRY?"):
            for item in selected: self.db.delete_entry(self.tree.item(item, "values")[0])
            self.refresh_all()

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="PartsBender_Master.csv")
        if path and self.db.export_to_csv(path): messagebox.showinfo("SUCCESS", f"DATA EXPORTED TO {path}")

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if path and self.db.import_from_csv(path): self.refresh_all(); messagebox.showinfo("SUCCESS", "DATA IMPORTED SUCCESSFULLY.")

    def save_settings(self):
        try:
            val = float(self.threshold_entry.get()); self.db.save_setting('compliance_threshold', str(val)); self.threshold = val; self.refresh_calendar(); messagebox.showinfo("SUCCESS", "SYSTEM PARAMETERS UPDATED.")
        except: messagebox.showerror("ERROR", "INVALID PARAMETER VALUE.")

    def trigger_yoshi(self):
        now = time.time()
        if now - self.last_yoshi_click_time < 1.0: self.yoshi_click_count += 1
        else: self.yoshi_click_count = 1
        self.last_yoshi_click_time = now
        messages = ["I can't believe you found me!", "The claw is our master", "The clawwwwwwwww!", "The clawwwwwwwww!", "Attack!"]
        msg_idx = min(self.yoshi_click_count - 1, len(messages) - 1); current_msg = messages[msg_idx]; is_attack = self.yoshi_click_count >= 5
        sw = self.root.winfo_screenwidth(); sh = self.root.winfo_screenheight()
        bx, by = 100 + (len(self.active_bubbles) % 5) * 260, 100 + (len(self.active_bubbles) // 5) * 120
        if by > sh - 200: by = 100
        bubble_win = tk.Toplevel(self.root); bubble_win.overrideredirect(True); bubble_win.attributes("-topmost", True); bubble_win.attributes("-transparentcolor", "magenta"); bubble_win.config(bg="magenta")
        bubble_canvas = tk.Canvas(bubble_win, width=250, height=100, bg="magenta", highlightthickness=0); bubble_canvas.pack()
        bubble_canvas.create_oval(5, 5, 245, 95, fill="white", outline=PB_GRAY, width=2)
        bubble_canvas.create_text(125, 50, text=current_msg, font=("Helvetica", 12, "bold"), fill="black", width=200)
        bubble_win.geometry(f"+{bx}+{by}"); self.active_bubbles.append(bubble_win); self.root.after(5000, lambda: self.remove_bubble(bubble_win))
        creature_win = tk.Toplevel(self.root); creature_win.overrideredirect(True); creature_win.attributes("-topmost", True); creature_win.attributes("-transparentcolor", "white"); creature_win.config(bg="white")
        canvas = tk.Canvas(creature_win, width=200, height=200, bg="white", highlightthickness=0); canvas.pack()
        body = canvas.create_rectangle(60, 100, 140, 200, fill=PB_RICH_PURPLE, outline=PB_NEON_CYAN, width=2)
        head = canvas.create_oval(50, 40, 150, 110, fill=PB_NEON_CYAN, outline=PB_RICH_PURPLE, width=2)
        eye_l = canvas.create_oval(75, 60, 90, 75, fill="white"); eye_r = canvas.create_oval(110, 60, 125, 75, fill="white")
        pupil_l = canvas.create_oval(80, 65, 85, 70, fill="black"); pupil_r = canvas.create_oval(115, 65, 120, 70, fill="black")
        ant_l = canvas.create_line(70, 45, 50, 20, fill=PB_NEON_PINK, width=3); ant_r = canvas.create_line(130, 45, 150, 20, fill=PB_NEON_PINK, width=3)
        arm_l = canvas.create_line(60, 130, 30, 160, fill=PB_NEON_CYAN, width=5); arm_r = canvas.create_line(140, 130, 170, 160, fill=PB_NEON_CYAN, width=5)
        speed = 35 if is_attack else 15
        def animate(x, frame):
            if x < sw:
                offset = 5 if frame % 2 == 0 else -5
                canvas.move(head, 0, offset); canvas.move(eye_l, 0, offset); canvas.move(eye_r, 0, offset); canvas.move(pupil_l, 0, offset); canvas.move(pupil_r, 0, offset)
                canvas.coords(arm_l, 60, 130, 30, 160 + offset * 2); canvas.coords(arm_r, 140, 130, 170, 160 - offset * 2)
                y = 600 + 20 * (frame % 4); creature_win.geometry(f"+{x}+{int(y)}"); self.root.after(30, lambda: animate(x + speed, frame + 1))
            else: creature_win.destroy()
        animate(0, 0)

    def remove_bubble(self, bubble):
        if bubble in self.active_bubbles: bubble.destroy(); self.active_bubbles.remove(bubble)

    def on_minimize(self, event):
        if self.root.state() == 'iconic' and not self.is_minimized: self.show_mini_widget()

    def on_restore(self, event):
        if self.root.state() == 'normal' and self.is_minimized:
            self.is_minimized = False
            if hasattr(self, 'widget'): self.widget.destroy()

    def show_mini_widget(self):
        self.is_minimized = True; self.widget = tk.Toplevel(self.root); self.widget.title("PB LITE"); self.widget.geometry("400x150+50+50"); self.widget.overrideredirect(True); self.widget.attributes("-topmost", True); self.widget.configure(bg=PB_DEEP_BLUE)
        tk.Label(self.widget, text="COMMAND LITE", font=("Helvetica", 12, "bold"), bg=PB_DEEP_BLUE, fg=PB_NEON_CYAN).pack(pady=20)
        tk.Button(self.widget, text="RESTORE COMMAND", font=("Helvetica", 11, "bold"), bg=PB_RICH_PURPLE, fg="white", command=self.restore_app).pack(side=tk.BOTTOM, pady=20)

    def restore_app(self):
        self.root.deiconify(); self.root.state('normal')
        if hasattr(self, 'widget'): self.widget.destroy()
        self.is_minimized = False

if __name__ == "__main__":
    pass
