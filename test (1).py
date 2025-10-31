import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from tkinter import font
from PIL import Image, ImageTk
from tkcalendar import Calendar
import cv2
import numpy as np
import sqlite3
from datetime import datetime
import os
import webbrowser
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, timedelta

# Database setup
def setup_database():
    conn = sqlite3.connect('hotel_booking_again.db')
    cursor = conn.cursor()
    
    cursor.execute('''CREATE TABLE IF NOT EXISTS bookings
                     (id INTEGER PRIMARY KEY AUTOINCREMENT,
                      booking_id TEXT,
                      guest_name TEXT,
                      guest_address TEXT,
                      guest_mobile TEXT,
                      second_guest_name TEXT,
                      second_guest_address TEXT,
                      second_guest_mobile TEXT,
                      second_guest_nos TEXT,
                      vehicle_no TEXT,
                      email TEXT,
                      id_proof_type TEXT,
                      id_proof_number TEXT,
                      checkin_time TEXT,
                      checkout_time TEXT,
                      checked_in_by TEXT,
                      checked_out_by TEXT,
                      booking_type TEXT,
                      rooms_booked INTEGER,
                      nights_booked INTEGER,
                      guests_count INTEGER,
                      purpose TEXT,
                      booking_amount REAL,
                      payment_method TEXT,
                      collected_by TEXT,
                      payment_account TEXT,
                      room_no TEXT,
                      fb_details TEXT,
                      image_path1 TEXT,
                      image_path2 TEXT,
                      image_path3 TEXT,
                      created_at TIMESTAMP DEFAULT (datetime('now', 'localtime')))''')
    conn.commit()
    conn.close()
    
setup_database()

class WebcamFrame:
    def __init__(self, parent, callback, label_text="Guest Photo"):
        self.parent = parent
        self.callback = callback
        self.captured_image = None
        self.is_capturing = False
        self.label_text = label_text
        
        # Create frame with modern styling
        self.frame = tk.Frame(parent, bg="#2c3e50", bd=2, relief=tk.RAISED)
        
        # Header
        header = tk.Frame(self.frame, bg="#34495e")
        header.pack(fill=tk.X, padx=5, pady=5)
        tk.Label(header, text=self.label_text, bg="#34495e", fg="white", 
                font=("Segoe UI", 10, "bold")).pack(pady=5)
        
        # Webcam display with border
        cam_frame = tk.Frame(self.frame, bg="#34495e", padx=5, pady=5)
        cam_frame.pack(padx=10, pady=10)
        self.canvas = tk.Canvas(cam_frame, width=200, height=150, bg="#7f8c8d", 
                               highlightthickness=0)
        self.canvas.pack()
        
        # Control buttons with modern style
        btn_frame = tk.Frame(self.frame, bg="#2c3e50")
        btn_frame.pack(pady=(0,10))
        
        style = ttk.Style()
        style.configure("Webcam.TButton", font=("Segoe UI", 9), padding=5)
        
        self.btn_start = ttk.Button(btn_frame, text="Start", command=self.start_webcam,
                                  style="Webcam.TButton")
        self.btn_start.grid(row=0, column=0, padx=5)
        
        self.btn_capture = ttk.Button(btn_frame, text="Capture", command=self.capture_image,
                                    state=tk.DISABLED, style="Webcam.TButton")
        self.btn_capture.grid(row=0, column=1, padx=5)
        
        self.btn_stop = ttk.Button(btn_frame, text="Stop", command=self.stop_webcam,
                                  state=tk.DISABLED, style="Webcam.TButton")
        self.btn_stop.grid(row=0, column=2, padx=5)
        
        # Initialize webcam
        self.vid = None
        self.photo = None
    
    def start_webcam(self):
        if not self.is_capturing:
            self.vid = cv2.VideoCapture(0)
            if not self.vid.isOpened():
                messagebox.showerror("Error", "Could not open webcam")
                return
            
            self.is_capturing = True
            self.btn_start.config(state=tk.DISABLED)
            self.btn_capture.config(state=tk.NORMAL)
            self.btn_stop.config(state=tk.NORMAL)
            self.update_webcam()
            self.canvas.delete("all")
    
    def stop_webcam(self):
        if self.is_capturing:
            self.is_capturing = False
            if self.vid.isOpened():
                self.vid.release()
            self.btn_start.config(state=tk.NORMAL)
            self.btn_capture.config(state=tk.DISABLED)
            self.btn_stop.config(state=tk.DISABLED)
            self.canvas.delete("all")
            self.canvas.create_text(100, 75, text="Webcam Stopped", 
                                  fill="white", font=("Arial", 10))
    
    def capture_image(self):
        if self.is_capturing and self.vid.isOpened():
            ret, frame = self.vid.read()
            if ret:
                self.captured_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.save_image()
    
    def save_image(self):
        if self.captured_image is not None:
            # Ensure captures directory exists
            os.makedirs('captures', exist_ok=True)
            
            # Generate unique filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            image_path = f"captures/{self.label_text.lower().replace(' ', '_')}_{timestamp}.jpg"
            
            # Save the image
            img = Image.fromarray(self.captured_image)
            img.save(image_path)
            
            # Call the callback with the image path
            self.callback(image_path)
            
            # Show success message
            messagebox.showinfo("Success", f"{self.label_text} captured and saved successfully!")
    
    def update_webcam(self):
        if self.is_capturing and self.vid.isOpened():
            ret, frame = self.vid.read()
            if ret:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(frame)
                img = img.resize((200, 150), Image.LANCZOS)
                self.photo = ImageTk.PhotoImage(image=img)
                self.canvas.create_image(0, 0, image=self.photo, anchor=tk.NW)
        
        if self.is_capturing:
            self.frame.after(15, self.update_webcam)
    
    def pack(self, **kwargs):
        self.frame.pack(**kwargs)
    
    def grid(self, **kwargs):
        self.frame.grid(**kwargs)

class HotelBookingSystem:
    def __init__(self, root):
        self.root = root
        self.root.title("Hotel Booking System")
        self.root.geometry("1400x800")
        self.root.configure(bg="#ecf0f1")
        
        # Set window icon
        try:
            self.root.iconbitmap('hotel_icon.ico')
        except:
            pass

        # Custom style configuration
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure colors and fonts
        self.bg_color = "#ecf0f1"
        self.sidebar_color = "#2c3e50"
        self.header_color = "#34495e"
        self.accent_color = "#3498db"
        self.font_primary = ("Segoe UI", 10)
        self.font_heading = ("Segoe UI", 12, "bold")
        
        # Configure styles
        self.style.configure("TFrame", background=self.bg_color)
        self.style.configure("TLabel", background=self.bg_color, foreground="#2c3e50", font=self.font_primary)
        self.style.configure("TButton", font=self.font_primary, padding=6)
        self.style.configure("Header.TLabel", font=self.font_heading, foreground=self.header_color)
        self.style.map("TButton", background=[('active', '#2980b9')])
        self.style.configure("Sidebar.TFrame", background=self.sidebar_color)
        self.style.configure("SidebarHeader.TLabel", background=self.sidebar_color, foreground="white", font=("Segoe UI", 12, "bold"))
        self.style.configure("Nav.TButton", background=self.sidebar_color, foreground="white", padding=10, anchor="w")
        self.style.map("Nav.TButton", background=[('active', '#34495e')])
        self.style.configure("Accent.TButton", background=self.accent_color, foreground="white")
        self.style.map("Accent.TButton", background=[('active', '#2980b9')])
        self.style.configure("Section.TLabelframe", background=self.bg_color, font=self.font_heading)
        self.style.configure("Section.TLabelframe.Label", background=self.bg_color)
        
        # Main container
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        # Create sidebar
        self.create_sidebar()
        
        # Content area
        self.content = ttk.Frame(self.main_container)
        self.content.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Initialize pages
        self.pages = {}
        self.current_page = None
        
        # Create all pages
        self.create_dashboard_page()
        self.create_booking_page()
        self.create_report_page()
        self.create_search_page()
        
        # Show booking page by default
        self.show_page("dashboard")

    def create_dashboard_page(self):
        # Dashboard page container
        dashboard_page = ttk.Frame(self.content)
        self.pages["dashboard"] = dashboard_page
        
        # Header
        header = ttk.Frame(dashboard_page, style='Header.TFrame')
        header.pack(fill=tk.X, pady=(0,10))
        ttk.Label(header, text="DASHBOARD", style='Header.TLabel').pack(side=tk.LEFT)
        
        # Refresh button
        refresh_btn = ttk.Button(header, text="🔄 Refresh", command=self.update_dashboard,
                                style='Accent.TButton')
        refresh_btn.pack(side=tk.RIGHT, padx=5)
        
        # Main content grid
        content_grid = ttk.Frame(dashboard_page)
        content_grid.pack(fill=tk.BOTH, expand=True)
        
        # Metrics frame (top row)
        metrics_frame = ttk.Frame(content_grid)
        metrics_frame.pack(fill=tk.X, pady=(0,20))
        
        # Metric cards
        self.metric_cards = {}
        metric_info = [
            ("Total Visitors Today", "visitors", "#3498db"),
            ("Total Revenue", "revenue", "#2ecc71"),
            ("Walk-in Customers Today", "walkins", "#e74c3c"),
            ("Rooms Booked Today", "rooms", "#9b59b6")
        ]
        
        for i, (title, key, color) in enumerate(metric_info):
            card = tk.Frame(metrics_frame, bg=color, bd=0, highlightthickness=0)
            card.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
            
            # Card content
            inner_frame = tk.Frame(card, bg="white", padx=10, pady=10)
            inner_frame.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
            
            # Title
            ttk.Label(inner_frame, text=title, background="white", 
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            
            # Value
            value_label = ttk.Label(inner_frame, text="0", background="white", 
                                   font=("Segoe UI", 18, "bold"))
            value_label.pack(anchor="w", pady=(5,0))
            
            # Change indicator
            change_frame = ttk.Frame(inner_frame, style='TFrame')
            change_frame.pack(anchor="w", pady=(5,0))
            
            self.metric_cards[key] = {
                "value": value_label,
                "change": ttk.Label(change_frame, text="", font=("Segoe UI", 8))
            }
            self.metric_cards[key]["change"].pack(side=tk.LEFT)
        
        # Charts frame (bottom row)
        charts_frame = ttk.Frame(content_grid)
        charts_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left chart (Bookings)
        left_chart_frame = ttk.Frame(charts_frame)
        left_chart_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,10))
        
        chart_header = ttk.Frame(left_chart_frame)
        chart_header.pack(fill=tk.X, pady=(0,5))
        ttk.Label(chart_header, text="Last 7 Days Bookings", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        
        self.bookings_chart_frame = ttk.Frame(left_chart_frame, style='TFrame')
        self.bookings_chart_frame.pack(fill=tk.BOTH, expand=True)
        
        # Right chart (Revenue)
        right_chart_frame = ttk.Frame(charts_frame)
        right_chart_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        chart_header = ttk.Frame(right_chart_frame)
        chart_header.pack(fill=tk.X, pady=(0,5))
        ttk.Label(chart_header, text="Last 30 Days Revenue", font=("Segoe UI", 10, "bold")).pack(side=tk.LEFT)
        
        self.revenue_chart_frame = ttk.Frame(right_chart_frame, style='TFrame')
        self.revenue_chart_frame.pack(fill=tk.BOTH, expand=True)
        
        # Initial data load
        self.update_dashboard()
    
    def update_dashboard(self):
        """Update all dashboard metrics and charts"""
        # Update metrics
        self.update_metrics()
        
        # Update charts
        self.update_bookings_chart()
        self.update_revenue_chart()
    
    def update_metrics(self):
        """Update the metric cards with current data"""
        conn = None
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            
            # Get today's date
            today = datetime.now().strftime("%Y-%m-%d")
            
            # 1. Total Visitors Today
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE date(checkin_time) = ?", (today,))
            visitors_today = cursor.fetchone()[0] or 0
            
            # 2. Total Revenue Today
            cursor.execute("SELECT SUM(booking_amount) FROM bookings WHERE date(checkin_time) = ?", (today,))
            revenue_today = cursor.fetchone()[0] or 0
            
            # 3. Walk-in Customers Today
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE booking_type = 'Walkin' AND date(checkin_time) = ?", (today,))
            walkins_today = cursor.fetchone()[0] or 0
            
            # 4. Rooms Booked Today
            cursor.execute("SELECT SUM(rooms_booked) FROM bookings WHERE date(checkin_time) = ?", (today,))
            rooms_today = cursor.fetchone()[0] or 0
            
            # Yesterday's data for comparison
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            
            # Yesterday's visitors
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE date(checkin_time) = ?", (yesterday,))
            visitors_yesterday = cursor.fetchone()[0] or 0
            visitors_change = self.calculate_change(visitors_yesterday, visitors_today)
            
            # Yesterday's revenue
            cursor.execute("SELECT SUM(booking_amount) FROM bookings WHERE date(checkin_time) = ?", (yesterday,))
            revenue_yesterday = cursor.fetchone()[0] or 0
            revenue_change = self.calculate_change(revenue_yesterday, revenue_today)
            
            # Yesterday's walk-ins
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE booking_type = 'Walkin' AND date(checkin_time) = ?", (yesterday,))
            walkins_yesterday = cursor.fetchone()[0] or 0
            walkins_change = self.calculate_change(walkins_yesterday, walkins_today)
            
            # Yesterday's rooms
            cursor.execute("SELECT SUM(rooms_booked) FROM bookings WHERE date(checkin_time) = ?", (yesterday,))
            rooms_yesterday = cursor.fetchone()[0] or 0
            rooms_change = self.calculate_change(rooms_yesterday, rooms_today)
            
            # Update the UI
            self.metric_cards["visitors"]["value"].config(text=str(visitors_today))
            self.update_change_indicator("visitors", visitors_change)
            
            self.metric_cards["revenue"]["value"].config(text=f"₹{revenue_today:,.2f}")
            self.update_change_indicator("revenue", revenue_change)
            
            self.metric_cards["walkins"]["value"].config(text=str(walkins_today))
            self.update_change_indicator("walkins", walkins_change)
            
            self.metric_cards["rooms"]["value"].config(text=str(rooms_today))
            self.update_change_indicator("rooms", rooms_change)
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to load dashboard metrics: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def calculate_change(self, old_value, new_value):
        """Calculate percentage change between two values"""
        if old_value == 0:
            return 0
        return ((new_value - old_value) / old_value) * 100
    
    def update_change_indicator(self, metric_key, change_percent):
        """Update the change indicator for a metric"""
        change_label = self.metric_cards[metric_key]["change"]
        
        if change_percent > 0:
            change_label.config(text=f"↑ {abs(change_percent):.1f}%", foreground="green")
        elif change_percent < 0:
            change_label.config(text=f"↓ {abs(change_percent):.1f}%", foreground="red")
        else:
            change_label.config(text="→ 0%", foreground="gray")
    
    def update_bookings_chart(self):
        """Update the bookings chart with last 7 days data"""
        conn = None
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            
            # Get dates for last 7 days
            dates = []
            booking_counts = []
            
            for i in range(6, -1, -1):
                date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                day_name = (datetime.now() - timedelta(days=i)).strftime("%a")
                dates.append(day_name)
                
                cursor.execute("SELECT COUNT(*) FROM bookings WHERE date(checkin_time) = ?", (date,))
                count = cursor.fetchone()[0] or 0
                booking_counts.append(count)
            
            # Create the chart
            fig, ax = plt.subplots(figsize=(5, 3), dpi=100)
            fig.patch.set_facecolor('#f5f5f5')
            ax.set_facecolor('#f5f5f5')
            
            bars = ax.bar(dates, booking_counts, color='#3498db')
            
            # Add value labels on top of bars
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}',
                        ha='center', va='bottom')
            
            ax.set_title('Daily Bookings', fontsize=10)
            ax.tick_params(axis='both', which='major', labelsize=8)
            plt.tight_layout()
            
            # Clear previous chart
            for widget in self.bookings_chart_frame.winfo_children():
                widget.destroy()
            
            # Embed in Tkinter
            canvas = FigureCanvasTkAgg(fig, master=self.bookings_chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to load bookings data: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create chart: {str(e)}")
        finally:
            if conn:
                conn.close()
            plt.close('all')
    
    def update_revenue_chart(self):
        """Update the revenue chart with last 30 days data"""
        conn = None
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            
            # Get dates for last 30 days
            dates = []
            revenue = []
            
            for i in range(29, -1, -1):
                date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                day_num = (datetime.now() - timedelta(days=i)).day
                dates.append(str(day_num))
                
                cursor.execute("SELECT SUM(booking_amount) FROM bookings WHERE date(checkin_time) = ?", (date,))
                amount = cursor.fetchone()[0] or 0
                revenue.append(amount)
            
            # Create the chart
            fig, ax = plt.subplots(figsize=(5, 3), dpi=100)
            fig.patch.set_facecolor('#f5f5f5')
            ax.set_facecolor('#f5f5f5')
            
            ax.plot(dates, revenue, color='#2ecc71', marker='o', markersize=4, linewidth=2)
            
            ax.set_title('Daily Revenue', fontsize=10)
            ax.tick_params(axis='both', which='major', labelsize=8)
            
            # Rotate x-axis labels for better readability
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            # Clear previous chart
            for widget in self.revenue_chart_frame.winfo_children():
                widget.destroy()
            
            # Embed in Tkinter
            canvas = FigureCanvasTkAgg(fig, master=self.revenue_chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
            
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to load revenue data: {str(e)}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create chart: {str(e)}")
        finally:
            if conn:
                conn.close()
            plt.close('all')    
    
    def create_sidebar(self):
        # Sidebar
        self.sidebar = ttk.Frame(self.main_container, width=220, style='Sidebar.TFrame')
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        self.sidebar.pack_propagate(False)
        
        # Sidebar header
        sidebar_header = ttk.Frame(self.sidebar, style='Sidebar.TFrame')
        sidebar_header.pack(fill=tk.X, pady=(10,20))
        ttk.Label(sidebar_header, text="HOTEL SYSTEM", style='SidebarHeader.TLabel').pack()
        
        # Navigation buttons
        nav_buttons = [
            ("📊 Dashboard", "dashboard"),
            ("📝 New Booking", "booking"),
            ("📊 Reports", "report"),
            ("🔍 Search", "search"),
        ]
        
        for text, page in nav_buttons:
            btn = ttk.Button(self.sidebar, text=text, style='Nav.TButton',
                            command=lambda p=page: self.show_page(p))
            btn.pack(fill=tk.X, padx=5, pady=3)
    
    def show_page(self, page_name):
        # Hide current page
        if self.current_page:
            self.pages[self.current_page].pack_forget()
        
        # Show new page
        self.current_page = page_name
        self.pages[page_name].pack(fill=tk.BOTH, expand=True)
    
    def create_booking_page(self):
        # Booking page container
        booking_page = ttk.Frame(self.content)
        self.pages["booking"] = booking_page
        
        # Variables to store form data
        self.booking_form_data = {
            'guest': {
                'booking_id': tk.StringVar(),
                'name': tk.StringVar(),
                'address': tk.StringVar(),
                'mobile': tk.StringVar(),
                'second_guest_name': tk.StringVar(),
                'second_guest_address': tk.StringVar(),
                'second_guest_mobile': tk.StringVar(),
                'second_guest_nos': tk.StringVar(),
                'vehicle_no': tk.StringVar(),
                'email': tk.StringVar(),
                'id_proof_type': tk.StringVar(value="Aadhar Card"),
                'id_proof_number': tk.StringVar()
            },
            'hotel': {
                'checkin_time': tk.StringVar(value=datetime.now().strftime("%Y-%m-%d %H:%M")),
                'checked_in_by': tk.StringVar(),
                'booking_type': tk.StringVar(value="Walkin"),
                'rooms_booked': tk.StringVar(value="1"),
                'nights_booked': tk.StringVar(value="1"),
                'guests_count': tk.StringVar(value="1"),
                'purpose': tk.StringVar(value="Business"),
                'booking_amount': tk.StringVar(value="0.00"),
                'payment_method': tk.StringVar(value="Pay at Hotel"),
                'collected_by': tk.StringVar(),
                'payment_account': tk.StringVar(value="Cash Counter"),
                'room_no': tk.StringVar(),
                'fb_details': tk.StringVar()
            },
            'image_path1': None,
            'image_path2': None,
            'image_path3': None
        }

        # Header
        header = ttk.Frame(booking_page, style='Header.TFrame')
        header.pack(fill=tk.X, pady=(0,10))
        ttk.Label(header, text="NEW BOOKING", style='Header.TLabel').pack(side=tk.LEFT)
        
        # Main content grid
        content_grid = ttk.Frame(booking_page)
        content_grid.pack(fill=tk.BOTH, expand=True)
        
        # Left column (Form)
        form_column = ttk.Frame(content_grid)
        form_column.grid(row=0, column=0, sticky="nsew", padx=(0,10))
        
        # Right column (Webcam)
        webcam_column = ttk.Frame(content_grid, width=350)
        webcam_column.grid(row=0, column=1, sticky="nsew")
        content_grid.columnconfigure(0, weight=3)
        content_grid.columnconfigure(1, weight=1)
        content_grid.rowconfigure(0, weight=1)
        
        # Guest Details Section
        guest_frame = ttk.LabelFrame(form_column, text="Guest Details", style='Section.TLabelframe')
        guest_frame.pack(fill=tk.X, pady=(0,15))
        
        # Guest fields grid
        guest_fields = [
            ("Booking ID", "booking_id", 0, 0),
            ("Full Name", "name", 0, 2),
            ("Address", "address", 1, 0, 3),
            ("Mobile", "mobile", 2, 0),
            ("Secondary Guest Name", "second_guest_name", 3, 0),
            ("Secondary Guest Address", "second_guest_address", 4, 0, 3),
            ("Secondary Guest Mobile", "second_guest_mobile", 5, 0),
            ("Additional Guests", "second_guest_nos", 6, 0),
            ("Vehicle Number", "vehicle_no", 6, 2),
            ("Email", "email", 7, 0),
            ("ID Proof Type", "id_proof_type", 8, 0),
            ("ID Proof Number", "id_proof_number", 8, 2)
        ]
        
        for field_info in guest_fields:
            if len(field_info) == 4:
                label, var_name, row, col = field_info
                colspan = 1
            else:
                label, var_name, row, col, colspan = field_info
                
            ttk.Label(guest_frame, text=label).grid(row=row, column=col, padx=5, pady=5, sticky="w")
            
            if var_name == "id_proof_type":
                id_proof_menu = ttk.OptionMenu(guest_frame, self.booking_form_data['guest'][var_name], 
                                            "Aadhar Card", "Aadhar Card", "Driving License", "Passport", "Other")
                id_proof_menu.grid(row=row, column=col+1, padx=5, pady=5, sticky="ew", columnspan=colspan)
            else:
                ttk.Entry(guest_frame, textvariable=self.booking_form_data['guest'][var_name], 
                        font=self.font_primary).grid(row=row, column=col+1, padx=5, pady=5, sticky="ew", columnspan=colspan)
        
        # Hotel Details Section
        hotel_frame = ttk.LabelFrame(form_column, text="Hotel Details", style='Section.TLabelframe')
        hotel_frame.pack(fill=tk.X, pady=(0,15))
        
        # Row 0: Check-in time and Room No
        ttk.Label(hotel_frame, text="Check-in Time").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        checkin_entry = ttk.Entry(hotel_frame, textvariable=self.booking_form_data['hotel']['checkin_time'], 
                                font=self.font_primary)
        checkin_entry.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

        # Calendar button for check-in
        def open_checkin_calendar():
            def set_checkin_date():
                selected_date = cal.get_date()
                selected_time = time_var.get()
                self.booking_form_data['hotel']['checkin_time'].set(f"{selected_date} {selected_time}")
                top.destroy()
            
            top = tk.Toplevel(self.root)
            top.title("Select Check-in Date and Time")
            top.geometry("300x300")
            
            cal = Calendar(top, selectmode='day', date_pattern='yyyy-mm-dd')
            cal.pack(pady=10)
            
            time_frame = ttk.Frame(top)
            time_frame.pack(pady=5)
            
            ttk.Label(time_frame, text="Time:").pack(side=tk.LEFT)
            time_var = tk.StringVar(value="12:00")
            time_entry = ttk.Entry(time_frame, textvariable=time_var, width=8)
            time_entry.pack(side=tk.LEFT, padx=5)
            
            ttk.Button(top, text="OK", command=set_checkin_date).pack(pady=10)
        
        calendar_btn = ttk.Button(hotel_frame, text="📅", width=3, command=open_checkin_calendar)
        calendar_btn.grid(row=0, column=1, padx=(0,5), sticky="e")

        # Room No field next to check-in time
        ttk.Label(hotel_frame, text="Room No").grid(row=0, column=2, padx=5, pady=5, sticky="w")
        ttk.Entry(hotel_frame, textvariable=self.booking_form_data['hotel']['room_no'], 
                font=self.font_primary).grid(row=0, column=3, padx=5, pady=5, sticky="ew")
        
        # Row 1: Checked in by
        ttk.Label(hotel_frame, text="Checked in by").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        ttk.Entry(hotel_frame, textvariable=self.booking_form_data['hotel']['checked_in_by'], 
                font=self.font_primary).grid(row=1, column=1, padx=5, pady=5, sticky="ew", columnspan=1)
        
        # Row 2: Booking Type and Rooms Booked
        ttk.Label(hotel_frame, text="Booking Type").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        booking_type_menu = ttk.OptionMenu(hotel_frame, self.booking_form_data['hotel']['booking_type'], 
                                        "Walkin", "Online", "Walkin")
        booking_type_menu.grid(row=2, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(hotel_frame, text="Rooms Booked").grid(row=2, column=2, padx=5, pady=5, sticky="w")
        ttk.Entry(hotel_frame, textvariable=self.booking_form_data['hotel']['rooms_booked'], 
                font=self.font_primary).grid(row=2, column=3, padx=5, pady=5, sticky="ew")
        
        # Row 3: Nights Booked and Guests Count
        ttk.Label(hotel_frame, text="Nights Booked").grid(row=3, column=0, padx=5, pady=5, sticky="w")
        ttk.Entry(hotel_frame, textvariable=self.booking_form_data['hotel']['nights_booked'], 
                font=self.font_primary).grid(row=3, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(hotel_frame, text="Guests Count").grid(row=3, column=2, padx=5, pady=5, sticky="w")
        ttk.Entry(hotel_frame, textvariable=self.booking_form_data['hotel']['guests_count'], 
                font=self.font_primary).grid(row=3, column=3, padx=5, pady=5, sticky="ew")
        
        # Row 4: Purpose and Booking Amount
        ttk.Label(hotel_frame, text="Purpose").grid(row=4, column=0, padx=5, pady=5, sticky="w")
        purpose_menu = ttk.OptionMenu(hotel_frame, self.booking_form_data['hotel']['purpose'], 
                                    "Business", "Business", "Holiday", "Other")
        purpose_menu.grid(row=4, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(hotel_frame, text="Booking Amount").grid(row=4, column=2, padx=5, pady=5, sticky="w")
        ttk.Entry(hotel_frame, textvariable=self.booking_form_data['hotel']['booking_amount'], 
                font=self.font_primary).grid(row=4, column=3, padx=5, pady=5, sticky="ew")
        
        # Row 5: Payment Method and Collected By
        ttk.Label(hotel_frame, text="Payment Method").grid(row=5, column=0, padx=5, pady=5, sticky="w")
        payment_method_menu = ttk.OptionMenu(hotel_frame, self.booking_form_data['hotel']['payment_method'], 
                                        "Pay at Hotel", "Pay at Hotel", "Online")
        payment_method_menu.grid(row=5, column=1, padx=5, pady=5, sticky="ew")

        ttk.Label(hotel_frame, text="Collected By").grid(row=5, column=2, padx=5, pady=5, sticky="w")
        ttk.Entry(hotel_frame, textvariable=self.booking_form_data['hotel']['collected_by'], 
                font=self.font_primary).grid(row=5, column=3, padx=5, pady=5, sticky="ew")
        
        # Row 6: Payment Account
        ttk.Label(hotel_frame, text="Payment Account").grid(row=6, column=0, padx=5, pady=5, sticky="w")
        
        payment_accounts = ["Cash Counter", "Phone Pay", "Google Pay", "Other"]
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT payment_account FROM bookings WHERE payment_account IS NOT NULL")
            accounts = cursor.fetchall()
            payment_accounts.extend([acc[0] for acc in accounts if acc[0] not in payment_accounts])
        except:
            pass
        
        payment_account_menu = ttk.OptionMenu(hotel_frame, self.booking_form_data['hotel']['payment_account'], 
                                        "Cash Counter", *payment_accounts)
        payment_account_menu.grid(row=6, column=1, padx=5, pady=5, sticky="ew")
        
        # Add new account button
        def add_new_account():
            new_account = simpledialog.askstring("New Payment Account", "Enter new payment account name:")
            if new_account:
                # Update the option menu
                menu = payment_account_menu["menu"]
                menu.add_command(label=new_account, 
                            command=lambda v=new_account: self.booking_form_data['hotel']['payment_account'].set(v))
                self.booking_form_data['hotel']['payment_account'].set(new_account)
        
        ttk.Button(hotel_frame, text="+ Add Account", command=add_new_account).grid(row=6, column=2, padx=5, pady=5)
        
        # Row 7: F&B Details
        ttk.Label(hotel_frame, text="F&B Details").grid(row=7, column=0, padx=5, pady=5, sticky="w")
        fb_entry = ttk.Entry(hotel_frame, textvariable=self.booking_form_data['hotel']['fb_details'], 
                            font=self.font_primary)
        fb_entry.grid(row=7, column=1, columnspan=3, padx=5, pady=5, sticky="ew")
        
        # Configure grid weights
        for i in range(8):
            hotel_frame.grid_rowconfigure(i, weight=1)
        for i in range(4):
            hotel_frame.grid_columnconfigure(i, weight=1)
            guest_frame.grid_columnconfigure(i, weight=1)
        
        # Webcam Section in the right column
        webcam_frame = ttk.Frame(webcam_column)
        webcam_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # First webcam for primary guest
        def update_image1(image_path):
            self.booking_form_data['image_path1'] = image_path
        
        self.webcam1 = WebcamFrame(webcam_frame, update_image1, "Primary Guest Photo")
        self.webcam1.pack(fill=tk.X, pady=5)
        
        # Second webcam for secondary guest
        def update_image2(image_path):
            self.booking_form_data['image_path2'] = image_path
        
        self.webcam2 = WebcamFrame(webcam_frame, update_image2, "Secondary Guest Photo")
        self.webcam2.pack(fill=tk.X, pady=5)
        
        # Third webcam for ID proof
        def update_image3(image_path):
            self.booking_form_data['image_path3'] = image_path
        
        self.webcam3 = WebcamFrame(webcam_frame, update_image3, "Additional Guest Photo")
        self.webcam3.pack(fill=tk.X, pady=5)
        
        # Save button at bottom
        save_frame = ttk.Frame(booking_page)
        save_frame.pack(fill=tk.X, pady=(10,0))
        
        save_btn = ttk.Button(save_frame, text="Save Booking", 
                            style='Accent.TButton', command=self.save_booking)
        save_btn.pack(side=tk.RIGHT, padx=5, pady=10)

    def create_report_page(self):
        # Report page container
        report_page = ttk.Frame(self.content)
        self.pages["report"] = report_page
        
        # Header
        header = ttk.Frame(report_page, style='Header.TFrame')
        header.pack(fill=tk.X, pady=(0,10))
        ttk.Label(header, text="BOOKING REPORTS", style='Header.TLabel').pack(side=tk.LEFT)
        
        # Filter controls
        filter_frame = ttk.Frame(report_page)
        filter_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(filter_frame, text="Filter by:").pack(side=tk.LEFT, padx=5)
        
        self.report_filter_type = tk.StringVar(value="all")
        ttk.Radiobutton(filter_frame, text="All Bookings", variable=self.report_filter_type, 
                        value="all").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(filter_frame, text="Today", variable=self.report_filter_type, 
                        value="today").pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(filter_frame, text="This Month", variable=self.report_filter_type, 
                        value="month").pack(side=tk.LEFT, padx=5)
        
        ttk.Button(filter_frame, text="Apply", command=self.load_report_data).pack(side=tk.LEFT, padx=10)
        ttk.Button(filter_frame, text="Export to Excel", command=self.export_report).pack(side=tk.RIGHT, padx=5)
        
        # Report table
        columns = ("ID", "Booking ID", "Guest Name", "Mobile", "Check-in", "Check-out", "Status", "Amount")
        self.report_tree = ttk.Treeview(report_page, columns=columns, show="headings", height=20)
        
        # Configure columns
        col_widths = [50, 100, 150, 100, 120, 120, 80, 80]
        for col, width in zip(columns, col_widths):
            self.report_tree.heading(col, text=col)
            self.report_tree.column(col, width=width, anchor=tk.CENTER)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(report_page, orient=tk.VERTICAL, command=self.report_tree.yview)
        self.report_tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.report_tree.pack(fill=tk.BOTH, expand=True)
        
        # Load initial data
        self.load_report_data()
    
    def load_report_data(self):
        """Reload report data from database"""
        # Clear existing data
        for item in self.report_tree.get_children():
            self.report_tree.delete(item)
        
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            
            # Get filter type
            filter_type = self.report_filter_type.get()
            
            if filter_type == "today":
                # Get current local date
                local_date = datetime.now().strftime("%Y-%m-%d")
                query = """SELECT id, booking_id, guest_name, guest_mobile, 
                        checkin_time, checkout_time, booking_amount 
                        FROM bookings WHERE date(checkin_time, 'localtime') = ?"""
                cursor.execute(query, (local_date,))
            elif filter_type == "month":
                # Get current local month
                local_month = datetime.now().strftime("%Y-%m")
                query = """SELECT id, booking_id, guest_name, guest_mobile, 
                        checkin_time, checkout_time, booking_amount 
                        FROM bookings WHERE strftime('%Y-%m', created_at, 'localtime') = ?"""
                cursor.execute(query, (local_month,))
            else:
                query = """SELECT id, booking_id, guest_name, guest_mobile, 
                        checkin_time, checkout_time, booking_amount 
                        FROM bookings"""
                cursor.execute(query)
            
            rows = cursor.fetchall()
            
            # Add data to treeview
            for row in rows:
                # Format check-in and check-out times
                checkin_time = row[4] if row[4] else "Not checked in"
                checkout_time = row[5] if row[5] else "Not checked out"
                
                status = "Checked Out" if row[5] else "Checked In"
                self.report_tree.insert("", tk.END, values=(
                    row[0], 
                    row[1], 
                    row[2], 
                    row[3], 
                    checkin_time,
                    checkout_time,
                    status, 
                    row[6]
                ))
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load report data: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def export_report(self):
        # Get filter type
        filter_type = self.report_filter_type.get()
        
        # Query database based on filter
        conn = sqlite3.connect('hotel_booking_again.db')
        cursor = conn.cursor()
        
        if filter_type == "today":
            query = "SELECT * FROM bookings WHERE date(checkin_time) = date('now')"
        elif filter_type == "month":
            query = "SELECT * FROM bookings WHERE strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')"
        else:
            query = "SELECT * FROM bookings"
        
        cursor.execute(query)
        rows = cursor.fetchall()
        conn.close()
        
        # Create CSV content
        csv_content = "ID,Booking ID,Guest Name,Mobile,Check-in,Check-out,Status,Amount\n"
        for row in rows:
            status = "Checked Out" if row[14] else "Checked In"
            csv_content += f"{row[0]},{row[1]},{row[2]},{row[4]},{row[13]},{row[14]},{status},{row[21]}\n"
        
        # Save to file
        filename = f"hotel_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        with open(filename, 'w') as f:
            f.write(csv_content)
        
        messagebox.showinfo("Export Successful", f"Report exported to {filename}")
        webbrowser.open(filename)
    
    def create_search_page(self):
        # Search page container
        search_page = ttk.Frame(self.content)
        self.pages["search"] = search_page
        
        # Header
        header = ttk.Frame(search_page, style='Header.TFrame')
        header.pack(fill=tk.X, pady=(0,10))
        ttk.Label(header, text="SEARCH BOOKING", style='Header.TLabel').pack(side=tk.LEFT)
        
        # Search controls
        search_frame = ttk.Frame(search_page)
        search_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(search_frame, text="Search by Booking ID:").pack(side=tk.LEFT, padx=5)
        
        self.search_entry = ttk.Entry(search_frame, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(search_frame, text="Search", command=self.search_booking).pack(side=tk.LEFT, padx=5)
        
        # Results frame
        results_frame = ttk.LabelFrame(search_page, text="Booking Details", style='Section.TLabelframe')
        results_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Create a notebook for tabs
        self.search_notebook = ttk.Notebook(results_frame)
        self.search_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Guest details tab
        guest_tab = ttk.Frame(self.search_notebook)
        self.search_notebook.add(guest_tab, text="Guest Details")
        
        # Hotel details tab
        hotel_tab = ttk.Frame(self.search_notebook)
        self.search_notebook.add(hotel_tab, text="Hotel Details")
        
        # Images tab
        images_tab = ttk.Frame(self.search_notebook)
        self.search_notebook.add(images_tab, text="Guest Images")
        
        # Create guest details fields
        self.guest_fields = {}
        guest_labels = ["Booking ID", "Guest Name", "Address", "Mobile", 
                       "Secondary Guest Name", "Secondary Guest Address", 
                       "Secondary Guest Mobile", "Additional Guests", "Vehicle No", 
                       "Email", "ID Proof Type", "ID Proof Number"]
        
        for i, label in enumerate(guest_labels):
            ttk.Label(guest_tab, text=label).grid(row=i, column=0, padx=5, pady=5, sticky="w")
            entry = ttk.Entry(guest_tab, state='readonly')
            entry.grid(row=i, column=1, padx=5, pady=5, sticky="ew")
            self.guest_fields[label.lower().replace(" ", "_")] = entry
        
        # Create hotel details fields
        self.hotel_fields = {}
        hotel_labels = [
            "Check-in Time", "Check-out Time", "Checked in by", "Checked out by",
            "Booking Type", "Rooms Booked", "Nights Booked", "Guests Count", 
            "Purpose", "Booking Amount", "Payment Method", "Collected By", 
            "Payment Account", "Room No", "F&B Details"
        ]
        
        for i, label in enumerate(hotel_labels):
            ttk.Label(hotel_tab, text=label).grid(row=i, column=0, padx=5, pady=5, sticky="w")
            entry = ttk.Entry(hotel_tab, state='readonly')
            entry.grid(row=i, column=1, padx=5, pady=5, sticky="ew")
            # Use consistent key naming (lowercase with underscores)
            field_key = label.lower().replace(" ", "_").replace("-", "_").replace("&", "and")
            self.hotel_fields[field_key] = entry
        
        # Configure grid weights
        guest_tab.columnconfigure(1, weight=1)
        hotel_tab.columnconfigure(1, weight=1)
        
        # Image display in images tab
        self.image_labels = []
        for i in range(3):
            frame = ttk.Frame(images_tab)
            frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            label = ttk.Label(frame)
            label.pack(fill=tk.BOTH, expand=True)
            self.image_labels.append(label)
        
        # Add check-out button
        check_out_frame = ttk.Frame(results_frame)
        check_out_frame.pack(fill=tk.X, pady=10)

        button_frame = ttk.Frame(results_frame)
        button_frame.pack(fill=tk.X, pady=10)
        
        self.check_out_btn = ttk.Button(check_out_frame, text="Check Out Guest", 
                                      style='Accent.TButton', command=self.check_out_guest,
                                      state=tk.DISABLED)
        self.check_out_btn.pack(side=tk.RIGHT, padx=5)

        # Delete button
        self.delete_btn = ttk.Button(button_frame, text="Delete Booking", 
                                style='Accent.TButton', command=self.delete_booking,
                                state=tk.DISABLED)
        self.delete_btn.pack(side=tk.RIGHT, padx=5)
    
    def check_out_guest(self):
        booking_id = self.search_entry.get().strip()
        if not booking_id:
            messagebox.showwarning("Warning", "No booking selected")
            return
        
        # Ask for staff name who is checking out the guest
        staff_name = simpledialog.askstring("Check Out", "Enter your name (staff checking out the guest):")
        if not staff_name:
            return
        
        # First check if already checked out
        conn = sqlite3.connect('hotel_booking_again.db')
        cursor = conn.cursor()
        cursor.execute("SELECT checkout_time FROM bookings WHERE booking_id = ?", (booking_id,))
        result = cursor.fetchone()
        
        if result and result[0]:
            messagebox.showwarning("Already Checked Out", "This guest has already been checked out")
            conn.close()
            return
        
        # Set current time as checkout time
        checkout_time = datetime.now().strftime("%Y-%m-%d %H:%M")
        
        try:
            # Update the booking with checkout time and staff name
            cursor.execute('''UPDATE bookings 
                            SET checkout_time = ?, checked_out_by = ?
                            WHERE booking_id = ?''',
                        (checkout_time, staff_name, booking_id))
            conn.commit()
            
            messagebox.showinfo("Success", f"Guest checked out successfully at {checkout_time}")
            
            # Refresh the search to show updated info
            self.search_booking()
            
            # Refresh the report view
            if hasattr(self, 'report_tree'):
                self.load_report_data()
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to check out guest: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def search_booking(self):
        booking_id = self.search_entry.get().strip()
        if not booking_id:
            messagebox.showwarning("Warning", "Please enter a Booking ID")
            return
        
        conn = None
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            
            cursor.execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,))
            booking = cursor.fetchone()
            
            if not booking:
                messagebox.showinfo("Not Found", "No booking found with that ID")
                # Clear all fields
                for field in self.guest_fields.values():
                    field.config(state='normal')
                    field.delete(0, tk.END)
                    field.config(state='readonly')
                for field in self.hotel_fields.values():
                    field.config(state='normal')
                    field.delete(0, tk.END)
                    field.config(state='readonly')
                for label in self.image_labels:
                    label.config(image=None)
                    label.image = None
                # Disable both buttons
                self.check_out_btn.config(state=tk.DISABLED)
                self.delete_btn.config(state=tk.DISABLED)
                return
            
            # Clear all fields first
            for field in self.guest_fields.values():
                field.config(state='normal')
                field.delete(0, tk.END)
                field.config(state='readonly')
                
            for field in self.hotel_fields.values():
                field.config(state='normal')
                field.delete(0, tk.END)
                field.config(state='readonly')
            
            # Clear images
            for label in self.image_labels:
                label.config(image=None)
                label.image = None
            
            # Define the exact mapping of database columns to form fields
            field_mapping = {
                # Guest Details
                'booking_id': (1, ""),
                'guest_name': (2, ""),
                'address': (3, ""),
                'mobile': (4, ""),
                'secondary_guest_name': (5, ""),
                'secondary_guest_address': (6, ""),
                'secondary_guest_mobile': (7, ""),
                'additional_guests': (8, ""),
                'vehicle_no': (9, ""),
                'email': (10, ""),
                'id_proof_type': (11, ""),
                'id_proof_number': (12, ""),
                # Hotel Details
                'check_in_time': (13, ""),
                'check_out_time': (14, ""),
                'checked_in_by': (15, ""),
                'checked_out_by': (16, ""),
                'booking_type': (17, ""),
                'rooms_booked': (18, "0"),
                'nights_booked': (19, "0"),
                'guests_count': (20, "0"),
                'purpose': (21, ""),
                'booking_amount': (22, "0.00"),
                'payment_method': (23, ""),
                'collected_by': (24, ""),
                'payment_account': (25, ""),
                'room_no': (26, ""),
                'fb_details': (27, "")
            }
            
            # Populate all fields
            for field_key, (col_index, default_value) in field_mapping.items():
                try:
                    value = booking[col_index] if booking[col_index] is not None else default_value
                    
                    # Handle special cases for dates/times
                    if field_key in ['check_in_time', 'check_out_time'] and value:
                        try:
                            # Format datetime for display
                            dt = datetime.strptime(value, "%Y-%m-%d %H:%M")
                            value = dt.strftime("%d-%m-%Y %H:%M")
                        except:
                            pass
                    
                    if field_key in self.guest_fields:
                        self.guest_fields[field_key].config(state='normal')
                        self.guest_fields[field_key].delete(0, tk.END)
                        self.guest_fields[field_key].insert(0, str(value))
                        self.guest_fields[field_key].config(state='readonly')
                    elif field_key in self.hotel_fields:
                        self.hotel_fields[field_key].config(state='normal')
                        self.hotel_fields[field_key].delete(0, tk.END)
                        self.hotel_fields[field_key].insert(0, str(value))
                        self.hotel_fields[field_key].config(state='readonly')
                except IndexError:
                    print(f"Warning: Column index {col_index} not found for {field_key}")
                    continue
                except Exception as e:
                    print(f"Error setting field {field_key}: {str(e)}")
                    continue
            
            # Handle image display
            try:
                image_paths = [booking[28], booking[29], booking[30]] if len(booking) > 28 else [None, None, None]
                for i, (label, path) in enumerate(zip(self.image_labels, image_paths)):
                    if path and os.path.exists(path):
                        img = Image.open(path)
                        img = img.resize((200, 200), Image.LANCZOS)
                        photo = ImageTk.PhotoImage(img)
                        label.config(image=photo)
                        label.image = photo
                    else:
                        label.config(image=None)
                        label.image = None
            except Exception as img_error:
                print(f"Image display error: {img_error}")
                for label in self.image_labels:
                    label.config(image=None)
                    label.image = None
            
            # Enable/disable buttons based on checkout status
            if booking[14]:  # If checkout_time exists
                self.check_out_btn.config(state=tk.DISABLED)
            else:
                self.check_out_btn.config(state=tk.NORMAL)
            
            # Always enable delete button if booking exists
            self.delete_btn.config(state=tk.NORMAL)
            
            # Switch to first tab
            self.search_notebook.select(0)
            
        except Exception as e:
            messagebox.showerror("Error", f"Database error: {str(e)}")
            print(f"Full error traceback: {e}")
            # Disable buttons on error
            self.check_out_btn.config(state=tk.DISABLED)
            self.delete_btn.config(state=tk.DISABLED)
        finally:
            if conn:
                conn.close()
    
    def save_booking(self):
        # Validate required fields
        if not self.booking_form_data['guest']['name'].get():
            messagebox.showerror("Error", "Guest name is required!")
            return
        
        if not self.booking_form_data['guest']['mobile'].get():
            messagebox.showerror("Error", "Mobile number is required!")
            return
        
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            
            cursor.execute('''INSERT INTO bookings (
                booking_id, guest_name, guest_address, guest_mobile, second_guest_name,
                second_guest_address, second_guest_mobile, second_guest_nos, vehicle_no,
                email, id_proof_type, id_proof_number, checkin_time, checked_in_by,
                booking_type, rooms_booked, nights_booked, guests_count, purpose,
                booking_amount, payment_method, collected_by, payment_account, room_no,
                fb_details, image_path1, image_path2, image_path3
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
            (
                self.booking_form_data['guest']['booking_id'].get(),
                self.booking_form_data['guest']['name'].get(),
                self.booking_form_data['guest']['address'].get(),
                self.booking_form_data['guest']['mobile'].get(),
                self.booking_form_data['guest']['second_guest_name'].get(),
                self.booking_form_data['guest']['second_guest_address'].get(),
                self.booking_form_data['guest']['second_guest_mobile'].get(),
                self.booking_form_data['guest']['second_guest_nos'].get(),
                self.booking_form_data['guest']['vehicle_no'].get(),
                self.booking_form_data['guest']['email'].get(),
                self.booking_form_data['guest']['id_proof_type'].get(),
                self.booking_form_data['guest']['id_proof_number'].get(),
                self.booking_form_data['hotel']['checkin_time'].get(),
                self.booking_form_data['hotel']['checked_in_by'].get(),
                self.booking_form_data['hotel']['booking_type'].get(),
                self.booking_form_data['hotel']['rooms_booked'].get() or 0,
                self.booking_form_data['hotel']['nights_booked'].get() or 0,
                self.booking_form_data['hotel']['guests_count'].get() or 0,
                self.booking_form_data['hotel']['purpose'].get(),
                self.booking_form_data['hotel']['booking_amount'].get() or 0,
                self.booking_form_data['hotel']['payment_method'].get(),
                self.booking_form_data['hotel']['collected_by'].get(),
                self.booking_form_data['hotel']['payment_account'].get(),
                self.booking_form_data['hotel']['room_no'].get(),
                self.booking_form_data['hotel']['fb_details'].get(),
                self.booking_form_data['image_path1'],
                self.booking_form_data['image_path2'],
                self.booking_form_data['image_path3']
            ))
            
            conn.commit()
            
            messagebox.showinfo("Success", "Booking saved successfully!")
            
            # Clear form
            for var in self.booking_form_data['guest'].values():
                if isinstance(var, tk.StringVar):
                    var.set('')
            for var in self.booking_form_data['hotel'].values():
                if isinstance(var, tk.StringVar):
                    var.set('')
            
            # Reset default values
            self.booking_form_data['guest']['id_proof_type'].set("Aadhar Card")
            self.booking_form_data['hotel']['booking_type'].set("Walkin")
            self.booking_form_data['hotel']['rooms_booked'].set("1")
            self.booking_form_data['hotel']['nights_booked'].set("1")
            self.booking_form_data['hotel']['guests_count'].set("1")
            self.booking_form_data['hotel']['purpose'].set("Business")
            self.booking_form_data['hotel']['payment_method'].set("Pay at Hotel")
            self.booking_form_data['hotel']['payment_account'].set("Cash Counter")
            
            self.booking_form_data['image_path1'] = None
            self.booking_form_data['image_path2'] = None
            self.booking_form_data['image_path3'] = None
            
            # Stop webcams
            self.webcam1.stop_webcam()
            self.webcam2.stop_webcam()
            self.webcam3.stop_webcam()

            # Refresh views
            self.refresh_all_views()
            
        except Exception as e:
            messagebox.showerror("Database Error", f"Error saving booking: {str(e)}")
        finally:
            if conn:
                conn.close()
    
    def delete_booking(self):
        booking_id = self.search_entry.get().strip()
        if not booking_id:
            messagebox.showwarning("Warning", "No booking selected")
            return

        # Confirm deletion
        if not messagebox.askyesno("Confirm Delete", 
                                f"Are you sure you want to delete booking {booking_id}?\nThis action cannot be undone!"):
            return

        conn = None
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()

            # Delete the booking
            cursor.execute("DELETE FROM bookings WHERE booking_id = ?", (booking_id,))
            conn.commit()

            if cursor.rowcount > 0:
                messagebox.showinfo("Success", f"Booking {booking_id} deleted successfully")
                
                # Clear the search fields
                self.search_entry.delete(0, tk.END)
                for field in self.guest_fields.values():
                    field.config(state='normal')
                    field.delete(0, tk.END)
                    field.config(state='readonly')
                for field in self.hotel_fields.values():
                    field.config(state='normal')
                    field.delete(0, tk.END)
                    field.config(state='readonly')
                for label in self.image_labels:
                    label.config(image=None)
                    label.image = None
                
                # Disable buttons
                self.check_out_btn.config(state=tk.DISABLED)
                self.delete_btn.config(state=tk.DISABLED)
                
                # Refresh the report view
                if hasattr(self, 'report_tree'):
                    self.load_report_data()
            else:
                messagebox.showwarning("Warning", f"No booking found with ID {booking_id}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to delete booking: {str(e)}")
        finally:
            if conn:
                conn.close()

    def refresh_all_views(self):
        """Refresh both report and search views after data changes"""
        if hasattr(self, 'report_tree'):
            self.load_report_data()
        
        # Clear search fields if search page is active
        if self.current_page == "search":
            self.search_entry.delete(0, tk.END)
            for field in self.guest_fields.values():
                field.config(state='normal')
                field.delete(0, tk.END)
                field.config(state='readonly')
            for field in self.hotel_fields.values():
                field.config(state='normal')
                field.delete(0, tk.END)
                field.config(state='readonly')
            for label in self.image_labels:
                label.config(image=None)
                label.image = None

# === SPLASH SCREEN ===
def show_splash():
    splash_root = tk.Tk()
    splash_root.overrideredirect(True)
    splash_root.geometry("400x250+600+300")
    splash_root.configure(bg="#2c3e50")

    try:
        image = Image.open("logo.png")
        image = image.resize((100, 100), Image.LANCZOS)
        logo = ImageTk.PhotoImage(image)
        img_label = tk.Label(splash_root, image=logo, bg="#2c3e50")
        img_label.image = logo
        img_label.pack(pady=(20, 10))
    except:
        tk.Label(splash_root, text="Hotel System", fg="#ecf0f1", bg="#2c3e50", 
                font=("Segoe UI", 16, "bold")).pack(pady=(40, 10))

    # Loading bar
    progress = ttk.Progressbar(splash_root, orient=tk.HORIZONTAL, 
                              length=200, mode='determinate')
    progress.pack(pady=20)
    
    # Loading text
    tk.Label(splash_root, text="Loading...", fg="white", bg="#2c3e50", 
            font=("Segoe UI", 12)).pack()

    def launch():
        splash_root.destroy()
        root = tk.Tk()
        app = HotelBookingSystem(root)
        root.mainloop()

    # Animate progress bar
    def update_progress(step=0):
        if step <= 100:
            progress['value'] = step
            splash_root.after(20, update_progress, step+2)
        else:
            launch()
    
    splash_root.after(100, update_progress)
    splash_root.mainloop()

# === LAUNCH THE APP ===
if __name__ == "__main__":
    show_splash()