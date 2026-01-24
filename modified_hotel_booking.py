import sys
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                              QLabel, QPushButton, QLineEdit, QComboBox, QFrame, QGridLayout,
                              QGroupBox, QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView,
                              QMessageBox, QInputDialog, QRadioButton, QButtonGroup, QScrollArea,
                              QSplitter, QProgressBar, QDialog, QDialogButtonBox, QCalendarWidget,
                              QTimeEdit, QSizePolicy)
from PyQt6.QtCore import Qt, QTimer, QDate, QTime, pyqtSignal
from PyQt6.QtGui import QPixmap, QImage, QFont, QColor, QPalette, QIcon
from PIL import Image
import cv2
import numpy as np
import sqlite3
from datetime import datetime, timedelta
import os
import webbrowser
import matplotlib.pyplot as plt
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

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


class WebcamFrame(QFrame):
    image_captured = pyqtSignal(str)
    
    def __init__(self, parent=None, label_text="Guest Photo"):
        super().__init__(parent)
        self.label_text = label_text
        self.captured_image = None
        self.is_capturing = False
        self.vid = None
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_webcam)
        
        self.setStyleSheet("background-color: #2c3e50; border-radius: 5px;")
        self.setFrameShape(QFrame.Shape.StyledPanel)
        
        layout = QVBoxLayout(self)
        
        # Header
        header = QLabel(self.label_text)
        header.setStyleSheet("color: white; font-weight: bold; background-color: #34495e; padding: 5px;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(header)
        
        # Webcam display
        self.canvas = QLabel()
        self.canvas.setFixedSize(200, 150)
        self.canvas.setStyleSheet("background-color: #7f8c8d; border-radius: 3px;")
        self.canvas.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.canvas, alignment=Qt.AlignmentFlag.AlignCenter)
        
        # Control buttons
        btn_layout = QHBoxLayout()
        
        self.btn_start = QPushButton("Start")
        self.btn_start.clicked.connect(self.start_webcam)
        self.btn_start.setStyleSheet("background-color: #3498db; color: white; padding: 5px 10px;")
        btn_layout.addWidget(self.btn_start)
        
        self.btn_capture = QPushButton("Capture")
        self.btn_capture.clicked.connect(self.capture_image)
        self.btn_capture.setEnabled(False)
        self.btn_capture.setStyleSheet("background-color: #2ecc71; color: white; padding: 5px 10px;")
        btn_layout.addWidget(self.btn_capture)
        
        self.btn_stop = QPushButton("Stop")
        self.btn_stop.clicked.connect(self.stop_webcam)
        self.btn_stop.setEnabled(False)
        self.btn_stop.setStyleSheet("background-color: #e74c3c; color: white; padding: 5px 10px;")
        btn_layout.addWidget(self.btn_stop)
        
        layout.addLayout(btn_layout)
    
    def start_webcam(self):
        if not self.is_capturing:
            self.vid = cv2.VideoCapture(0)
            if not self.vid.isOpened():
                QMessageBox.critical(self, "Error", "Could not open webcam")
                return
            
            self.is_capturing = True
            self.btn_start.setEnabled(False)
            self.btn_capture.setEnabled(True)
            self.btn_stop.setEnabled(True)
            self.timer.start(15)
    
    def stop_webcam(self):
        if self.is_capturing:
            self.is_capturing = False
            self.timer.stop()
            if self.vid and self.vid.isOpened():
                self.vid.release()
            self.btn_start.setEnabled(True)
            self.btn_capture.setEnabled(False)
            self.btn_stop.setEnabled(False)
            self.canvas.clear()
            self.canvas.setText("Webcam Stopped")
            self.canvas.setStyleSheet("background-color: #7f8c8d; color: white;")
    
    def capture_image(self):
        if self.is_capturing and self.vid and self.vid.isOpened():
            ret, frame = self.vid.read()
            if ret:
                self.captured_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                self.save_image()
    
    def save_image(self):
        if self.captured_image is not None:
            os.makedirs('captures', exist_ok=True)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            image_path = f"captures/{self.label_text.lower().replace(' ', '_')}_{timestamp}.jpg"
            
            img = Image.fromarray(self.captured_image)
            img.save(image_path)
            
            self.image_captured.emit(image_path)
            QMessageBox.information(self, "Success", f"{self.label_text} captured and saved!")
    
    def update_webcam(self):
        if self.is_capturing and self.vid and self.vid.isOpened():
            ret, frame = self.vid.read()
            if ret:
                frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = frame.shape
                bytes_per_line = ch * w
                qt_image = QImage(frame.data, w, h, bytes_per_line, QImage.Format.Format_RGB888)
                pixmap = QPixmap.fromImage(qt_image).scaled(200, 150, Qt.AspectRatioMode.KeepAspectRatio)
                self.canvas.setPixmap(pixmap)


class DateTimeDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Select Date and Time")
        self.setModal(True)
        
        layout = QVBoxLayout(self)
        
        self.calendar = QCalendarWidget()
        layout.addWidget(self.calendar)
        
        time_layout = QHBoxLayout()
        time_layout.addWidget(QLabel("Time:"))
        self.time_edit = QTimeEdit()
        self.time_edit.setTime(QTime(12, 0))
        self.time_edit.setDisplayFormat("HH:mm")
        time_layout.addWidget(self.time_edit)
        layout.addLayout(time_layout)
        
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_datetime(self):
        date = self.calendar.selectedDate().toString("yyyy-MM-dd")
        time = self.time_edit.time().toString("HH:mm")
        return f"{date} {time}"


class HotelBookingSystem(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hotel Booking System Develop By AYUB AHMAD")
        self.setGeometry(100, 100, 1200, 600)
        self.setStyleSheet("background-color: #ecf0f1;")
        
        # Colors
        self.bg_color = "#ecf0f1"
        self.sidebar_color = "#2c3e50"
        self.header_color = "#34495e"
        self.accent_color = "#3498db"
        
        # Initialize form data storage
        self.form_data = {
            'image_path1': None,
            'image_path2': None,
            'image_path3': None
        }
        
        # Main container
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Create sidebar
        self.create_sidebar(main_layout)
        
        # Content area
        self.content_stack = QWidget()
        self.content_layout = QVBoxLayout(self.content_stack)
        main_layout.addWidget(self.content_stack, stretch=1)
        
        # Create pages
        self.pages = {}
        self.create_dashboard_page()
        self.create_booking_page()
        self.create_report_page()
        self.create_search_page()
        
        # Show dashboard by default
        self.show_page("dashboard")
    
    def create_sidebar(self, parent_layout):
        sidebar = QFrame()
        sidebar.setFixedWidth(220)
        sidebar.setStyleSheet(f"background-color: {self.sidebar_color};")
        
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(10, 20, 10, 20)
        
        # Header
        header = QLabel("HOTEL SYSTEM")
        header.setStyleSheet("color: white; font-size: 16px; font-weight: bold;")
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sidebar_layout.addWidget(header)
        sidebar_layout.addSpacing(30)
        
        # Navigation buttons
        nav_items = [
            ("📊 Dashboard", "dashboard"),
            ("📝 New Booking", "booking"),
            ("📊 Reports", "report"),
            ("🔍 Search", "search"),
        ]
        
        for text, page in nav_items:
            btn = QPushButton(text)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #34495e;
                    color: white;
                    border: none;
                    padding: 12px;
                    text-align: left;
                    font-size: 13px;
                }
                QPushButton:hover {
                    background-color: #4a6278;
                }
            """)
            btn.clicked.connect(lambda checked, p=page: self.show_page(p))
            sidebar_layout.addWidget(btn)
        
        sidebar_layout.addStretch()
        parent_layout.addWidget(sidebar)
    
    def show_page(self, page_name):
        for name, page in self.pages.items():
            page.setVisible(name == page_name)
    
    def create_dashboard_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        header_layout = QHBoxLayout()
        title = QLabel("DASHBOARD")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        header_layout.addWidget(title)
        
        refresh_btn = QPushButton("🔄 Refresh")
        refresh_btn.setStyleSheet("background-color: #3498db; color: white; padding: 8px 15px;")
        refresh_btn.clicked.connect(self.update_dashboard)
        header_layout.addStretch()
        header_layout.addWidget(refresh_btn)
        layout.addLayout(header_layout)
        
        # Metrics cards
        metrics_layout = QHBoxLayout()
        self.metric_cards = {}
        
        metrics_info = [
            ("Total Visitors Today", "visitors", "#3498db"),
            ("Total Revenue", "revenue", "#2ecc71"),
            ("Walk-in Customers", "walkins", "#e74c3c"),
            ("Rooms Booked Today", "rooms", "#9b59b6")
        ]
        
        for title_text, key, color in metrics_info:
            card = QFrame()
            card.setStyleSheet(f"background-color: white; border-left: 4px solid {color}; border-radius: 5px;")
            card_layout = QVBoxLayout(card)
            
            title_label = QLabel(title_text)
            title_label.setStyleSheet("font-weight: bold; color: #7f8c8d;")
            card_layout.addWidget(title_label)
            
            value_label = QLabel("0")
            value_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
            card_layout.addWidget(value_label)
            
            change_label = QLabel("")
            change_label.setStyleSheet("font-size: 11px;")
            card_layout.addWidget(change_label)
            
            self.metric_cards[key] = {"value": value_label, "change": change_label}
            metrics_layout.addWidget(card)
        
        layout.addLayout(metrics_layout)
        
        # Charts
        charts_layout = QHBoxLayout()
        
        # Bookings chart
        self.bookings_chart_widget = QWidget()
        self.bookings_chart_layout = QVBoxLayout(self.bookings_chart_widget)
        bookings_label = QLabel("Last 7 Days Bookings")
        bookings_label.setStyleSheet("font-weight: bold;")
        self.bookings_chart_layout.addWidget(bookings_label)
        charts_layout.addWidget(self.bookings_chart_widget)
        
        # Revenue chart
        self.revenue_chart_widget = QWidget()
        self.revenue_chart_layout = QVBoxLayout(self.revenue_chart_widget)
        revenue_label = QLabel("Last 30 Days Revenue")
        revenue_label.setStyleSheet("font-weight: bold;")
        self.revenue_chart_layout.addWidget(revenue_label)
        charts_layout.addWidget(self.revenue_chart_widget)
        
        layout.addLayout(charts_layout)
        
        self.pages["dashboard"] = page
        self.content_layout.addWidget(page)
        
        self.update_dashboard()
    
    def update_dashboard(self):
        self.update_metrics()
        self.update_bookings_chart()
        self.update_revenue_chart()
    
    def update_metrics(self):
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            today = datetime.now().strftime("%Y-%m-%d")
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            
            # Today's data
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE date(checkin_time) = ?", (today,))
            visitors_today = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT SUM(booking_amount) FROM bookings WHERE date(checkin_time) = ?", (today,))
            revenue_today = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE booking_type = 'Walkin' AND date(checkin_time) = ?", (today,))
            walkins_today = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT SUM(rooms_booked) FROM bookings WHERE date(checkin_time) = ?", (today,))
            rooms_today = cursor.fetchone()[0] or 0
            
            # Yesterday's data for comparison
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE date(checkin_time) = ?", (yesterday,))
            visitors_yesterday = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT SUM(booking_amount) FROM bookings WHERE date(checkin_time) = ?", (yesterday,))
            revenue_yesterday = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT COUNT(*) FROM bookings WHERE booking_type = 'Walkin' AND date(checkin_time) = ?", (yesterday,))
            walkins_yesterday = cursor.fetchone()[0] or 0
            
            cursor.execute("SELECT SUM(rooms_booked) FROM bookings WHERE date(checkin_time) = ?", (yesterday,))
            rooms_yesterday = cursor.fetchone()[0] or 0
            
            conn.close()
            
            # Update UI
            self.metric_cards["visitors"]["value"].setText(str(visitors_today))
            self.metric_cards["revenue"]["value"].setText(f"₹{revenue_today:,.2f}")
            self.metric_cards["walkins"]["value"].setText(str(walkins_today))
            self.metric_cards["rooms"]["value"].setText(str(rooms_today))
            
            # Update change indicators
            self.update_change_indicator("visitors", visitors_yesterday, visitors_today)
            self.update_change_indicator("revenue", revenue_yesterday, revenue_today)
            self.update_change_indicator("walkins", walkins_yesterday, walkins_today)
            self.update_change_indicator("rooms", rooms_yesterday, rooms_today)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load metrics: {str(e)}")
    
    def update_change_indicator(self, key, old_val, new_val):
        if old_val == 0:
            change = 0
        else:
            change = ((new_val - old_val) / old_val) * 100
        
        label = self.metric_cards[key]["change"]
        if change > 0:
            label.setText(f"↑ {abs(change):.1f}%")
            label.setStyleSheet("color: green; font-size: 11px;")
        elif change < 0:
            label.setText(f"↓ {abs(change):.1f}%")
            label.setStyleSheet("color: red; font-size: 11px;")
        else:
            label.setText("→ 0%")
            label.setStyleSheet("color: gray; font-size: 11px;")
    
    def update_bookings_chart(self):
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            
            dates = []
            counts = []
            
            for i in range(6, -1, -1):
                date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                day_name = (datetime.now() - timedelta(days=i)).strftime("%a")
                dates.append(day_name)
                
                cursor.execute("SELECT COUNT(*) FROM bookings WHERE date(checkin_time) = ?", (date,))
                counts.append(cursor.fetchone()[0] or 0)
            
            conn.close()
            
            # Clear old chart
            for i in reversed(range(self.bookings_chart_layout.count())):
                widget = self.bookings_chart_layout.itemAt(i).widget()
                if widget and isinstance(widget, FigureCanvas):
                    widget.deleteLater()
            
            fig, ax = plt.subplots(figsize=(5, 3), dpi=100)
            fig.patch.set_facecolor('#f5f5f5')
            ax.set_facecolor('#f5f5f5')
            ax.bar(dates, counts, color='#3498db')
            ax.set_title('Daily Bookings', fontsize=10)
            plt.tight_layout()
            
            canvas = FigureCanvas(fig)
            self.bookings_chart_layout.addWidget(canvas)
            plt.close(fig)
            
        except Exception as e:
            print(f"Chart error: {e}")
    
    def update_revenue_chart(self):
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            
            dates = []
            revenue = []
            
            for i in range(29, -1, -1):
                date = (datetime.now() - timedelta(days=i)).strftime("%Y-%m-%d")
                dates.append(str((datetime.now() - timedelta(days=i)).day))
                
                cursor.execute("SELECT SUM(booking_amount) FROM bookings WHERE date(checkin_time) = ?", (date,))
                revenue.append(cursor.fetchone()[0] or 0)
            
            conn.close()
            
            # Clear old chart
            for i in reversed(range(self.revenue_chart_layout.count())):
                widget = self.revenue_chart_layout.itemAt(i).widget()
                if widget and isinstance(widget, FigureCanvas):
                    widget.deleteLater()
            
            fig, ax = plt.subplots(figsize=(5, 3), dpi=100)
            fig.patch.set_facecolor('#f5f5f5')
            ax.set_facecolor('#f5f5f5')
            ax.plot(dates, revenue, color='#2ecc71', marker='o', markersize=4)
            ax.set_title('Daily Revenue', fontsize=10)
            plt.xticks(rotation=45)
            plt.tight_layout()
            
            canvas = FigureCanvas(fig)
            self.revenue_chart_layout.addWidget(canvas)
            plt.close(fig)
            
        except Exception as e:
            print(f"Chart error: {e}")
    
    def create_booking_page(self):
        page = QWidget()
        main_layout = QVBoxLayout(page)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # Header
        title = QLabel("NEW BOOKING")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        main_layout.addWidget(title)
        
        # Scroll area for form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        content_layout = QHBoxLayout(scroll_content)
        
        # Left: Form
        form_widget = QWidget()
        form_layout = QVBoxLayout(form_widget)
        
        # Guest Details
        guest_group = QGroupBox("Guest Details")
        guest_grid = QGridLayout(guest_group)
        
        self.guest_fields = {}
        guest_field_info = [
            ("Booking ID", "booking_id", 0, 0),
            ("Full Name", "name", 0, 2),
            ("Address", "address", 1, 0),
            ("Mobile", "mobile", 2, 0),
            ("Secondary Guest Name", "second_guest_name", 3, 0),
            ("Secondary Guest Address", "second_guest_address", 4, 0),
            ("Secondary Guest Mobile", "second_guest_mobile", 5, 0),
            ("Additional Guests", "second_guest_nos", 6, 0),
            ("Vehicle Number", "vehicle_no", 6, 2),
            ("Email", "email", 7, 0),
            ("ID Proof Number", "id_proof_number", 8, 2)
        ]
        
        for label, key, row, col in guest_field_info:
            guest_grid.addWidget(QLabel(label), row, col)
            entry = QLineEdit()
            guest_grid.addWidget(entry, row, col + 1)
            self.guest_fields[key] = entry
        
        # ID Proof Type dropdown
        guest_grid.addWidget(QLabel("ID Proof Type"), 8, 0)
        self.id_proof_combo = QComboBox()
        self.id_proof_combo.addItems(["Aadhar Card", "Driving License", "Passport", "Other"])
        guest_grid.addWidget(self.id_proof_combo, 8, 1)
        
        form_layout.addWidget(guest_group)
        
        # Hotel Details
        hotel_group = QGroupBox("Hotel Details")
        hotel_grid = QGridLayout(hotel_group)
        
        self.hotel_fields = {}
        
        # Check-in time
        hotel_grid.addWidget(QLabel("Check-in Time"), 0, 0)
        self.checkin_edit = QLineEdit(datetime.now().strftime("%Y-%m-%d %H:%M"))
        hotel_grid.addWidget(self.checkin_edit, 0, 1)
        
        calendar_btn = QPushButton("📅")
        calendar_btn.setFixedWidth(30)
        calendar_btn.clicked.connect(self.open_checkin_calendar)
        hotel_grid.addWidget(calendar_btn, 0, 1, Qt.AlignmentFlag.AlignRight)
        
        hotel_grid.addWidget(QLabel("Room No"), 0, 2)
        self.hotel_fields['room_no'] = QLineEdit()
        hotel_grid.addWidget(self.hotel_fields['room_no'], 0, 3)
        
        hotel_grid.addWidget(QLabel("Checked in by"), 1, 0)
        self.hotel_fields['checked_in_by'] = QLineEdit()
        hotel_grid.addWidget(self.hotel_fields['checked_in_by'], 1, 1)
        
        hotel_grid.addWidget(QLabel("Booking Type"), 2, 0)
        self.booking_type_combo = QComboBox()
        self.booking_type_combo.addItems(["Walkin", "Online"])
        hotel_grid.addWidget(self.booking_type_combo, 2, 1)
        
        hotel_grid.addWidget(QLabel("Rooms Booked"), 2, 2)
        self.hotel_fields['rooms_booked'] = QLineEdit("1")
        hotel_grid.addWidget(self.hotel_fields['rooms_booked'], 2, 3)
        
        hotel_grid.addWidget(QLabel("Nights Booked"), 3, 0)
        self.hotel_fields['nights_booked'] = QLineEdit("1")
        hotel_grid.addWidget(self.hotel_fields['nights_booked'], 3, 1)
        
        hotel_grid.addWidget(QLabel("Guests Count"), 3, 2)
        self.hotel_fields['guests_count'] = QLineEdit("1")
        hotel_grid.addWidget(self.hotel_fields['guests_count'], 3, 3)
        
        hotel_grid.addWidget(QLabel("Purpose"), 4, 0)
        self.purpose_combo = QComboBox()
        self.purpose_combo.addItems(["Business", "Holiday", "Other"])
        hotel_grid.addWidget(self.purpose_combo, 4, 1)
        
        hotel_grid.addWidget(QLabel("Booking Amount"), 4, 2)
        self.hotel_fields['booking_amount'] = QLineEdit("0.00")
        hotel_grid.addWidget(self.hotel_fields['booking_amount'], 4, 3)
        
        hotel_grid.addWidget(QLabel("Payment Method"), 5, 0)
        self.payment_method_combo = QComboBox()
        self.payment_method_combo.addItems(["Pay at Hotel", "Online"])
        hotel_grid.addWidget(self.payment_method_combo, 5, 1)
        
        hotel_grid.addWidget(QLabel("Collected By"), 5, 2)
        self.hotel_fields['collected_by'] = QLineEdit()
        hotel_grid.addWidget(self.hotel_fields['collected_by'], 5, 3)
        
        hotel_grid.addWidget(QLabel("Payment Account"), 6, 0)
        self.payment_account_combo = QComboBox()
        self.payment_account_combo.addItems(["Cash Counter", "Phone Pay", "Google Pay", "Other"])
        hotel_grid.addWidget(self.payment_account_combo, 6, 1)
        
        hotel_grid.addWidget(QLabel("F&B Details"), 7, 0)
        self.hotel_fields['fb_details'] = QLineEdit()
        hotel_grid.addWidget(self.hotel_fields['fb_details'], 7, 1, 1, 3)
        
        form_layout.addWidget(hotel_group)
        content_layout.addWidget(form_widget, stretch=3)
        
        # Right: Webcams
        webcam_widget = QWidget()
        webcam_layout = QVBoxLayout(webcam_widget)
        
        self.webcam1 = WebcamFrame(label_text="Primary Guest Photo")
        self.webcam1.image_captured.connect(lambda p: self.set_image_path(1, p))
        webcam_layout.addWidget(self.webcam1)
        
        self.webcam2 = WebcamFrame(label_text="Secondary Guest Photo")
        self.webcam2.image_captured.connect(lambda p: self.set_image_path(2, p))
        webcam_layout.addWidget(self.webcam2)
        
        self.webcam3 = WebcamFrame(label_text="Additional Photo")
        self.webcam3.image_captured.connect(lambda p: self.set_image_path(3, p))
        webcam_layout.addWidget(self.webcam3)
        
        webcam_layout.addStretch()
        content_layout.addWidget(webcam_widget, stretch=1)
        
        scroll.setWidget(scroll_content)
        main_layout.addWidget(scroll)
        
        # Save button
        save_btn = QPushButton("Save Booking")
        save_btn.setStyleSheet("background-color: #3498db; color: white; padding: 12px; font-size: 14px;")
        save_btn.clicked.connect(self.save_booking)
        main_layout.addWidget(save_btn, alignment=Qt.AlignmentFlag.AlignRight)
        
        self.pages["booking"] = page
        self.content_layout.addWidget(page)
    
    def set_image_path(self, num, path):
        self.form_data[f'image_path{num}'] = path
    
    def open_checkin_calendar(self):
        dialog = DateTimeDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.checkin_edit.setText(dialog.get_datetime())
    
    def create_report_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("BOOKING REPORTS")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(title)
        
        # Filter controls
        filter_layout = QHBoxLayout()
        filter_layout.addWidget(QLabel("Filter by:"))
        
        self.filter_group = QButtonGroup()
        self.filter_all = QRadioButton("All Bookings")
        self.filter_all.setChecked(True)
        self.filter_today = QRadioButton("Today")
        self.filter_month = QRadioButton("This Month")
        
        self.filter_group.addButton(self.filter_all, 0)
        self.filter_group.addButton(self.filter_today, 1)
        self.filter_group.addButton(self.filter_month, 2)
        
        filter_layout.addWidget(self.filter_all)
        filter_layout.addWidget(self.filter_today)
        filter_layout.addWidget(self.filter_month)
        
        apply_btn = QPushButton("Apply")
        apply_btn.clicked.connect(self.load_report_data)
        filter_layout.addWidget(apply_btn)
        
        filter_layout.addStretch()
        
        export_btn = QPushButton("Export to CSV")
        export_btn.clicked.connect(self.export_report)
        filter_layout.addWidget(export_btn)
        
        layout.addLayout(filter_layout)
        
        # Table
        self.report_table = QTableWidget()
        self.report_table.setColumnCount(8)
        self.report_table.setHorizontalHeaderLabels(["ID", "Booking ID", "Guest Name", "Mobile", "Check-in", "Check-out", "Status", "Amount"])
        self.report_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.report_table)
        
        self.pages["report"] = page
        self.content_layout.addWidget(page)
        
        self.load_report_data()
    
    def load_report_data(self):
        self.report_table.setRowCount(0)
        
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            
            filter_id = self.filter_group.checkedId()
            
            if filter_id == 1:  # Today
                today = datetime.now().strftime("%Y-%m-%d")
                query = "SELECT id, booking_id, guest_name, guest_mobile, checkin_time, checkout_time, booking_amount FROM bookings WHERE date(checkin_time) = ?"
                cursor.execute(query, (today,))
            elif filter_id == 2:  # Month
                month = datetime.now().strftime("%Y-%m")
                query = "SELECT id, booking_id, guest_name, guest_mobile, checkin_time, checkout_time, booking_amount FROM bookings WHERE strftime('%Y-%m', created_at) = ?"
                cursor.execute(query, (month,))
            else:  # All
                query = "SELECT id, booking_id, guest_name, guest_mobile, checkin_time, checkout_time, booking_amount FROM bookings"
                cursor.execute(query)
            
            rows = cursor.fetchall()
            conn.close()
            
            for row in rows:
                row_pos = self.report_table.rowCount()
                self.report_table.insertRow(row_pos)
                
                status = "Checked Out" if row[5] else "Checked In"
                
                self.report_table.setItem(row_pos, 0, QTableWidgetItem(str(row[0])))
                self.report_table.setItem(row_pos, 1, QTableWidgetItem(str(row[1] or "")))
                self.report_table.setItem(row_pos, 2, QTableWidgetItem(str(row[2] or "")))
                self.report_table.setItem(row_pos, 3, QTableWidgetItem(str(row[3] or "")))
                self.report_table.setItem(row_pos, 4, QTableWidgetItem(str(row[4] or "Not checked in")))
                self.report_table.setItem(row_pos, 5, QTableWidgetItem(str(row[5] or "Not checked out")))
                self.report_table.setItem(row_pos, 6, QTableWidgetItem(status))
                self.report_table.setItem(row_pos, 7, QTableWidgetItem(str(row[6] or 0)))
                
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load data: {str(e)}")
    
    def export_report(self):
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM bookings")
            rows = cursor.fetchall()
            conn.close()
            
            filename = f"hotel_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            with open(filename, 'w') as f:
                f.write("ID,Booking ID,Guest Name,Mobile,Check-in,Check-out,Amount\n")
                for row in rows:
                    f.write(f"{row[0]},{row[1]},{row[2]},{row[4]},{row[13]},{row[14]},{row[22]}\n")
            
            QMessageBox.information(self, "Success", f"Exported to {filename}")
            webbrowser.open(filename)
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Export failed: {str(e)}")
    
    def create_search_page(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        
        title = QLabel("SEARCH BOOKING")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #2c3e50;")
        layout.addWidget(title)
        
        # Search controls
        search_layout = QHBoxLayout()
        search_layout.addWidget(QLabel("Search by Booking ID:"))
        self.search_input = QLineEdit()
        self.search_input.setFixedWidth(300)
        search_layout.addWidget(self.search_input)
        
        search_btn = QPushButton("Search")
        search_btn.clicked.connect(self.search_booking)
        search_layout.addWidget(search_btn)
        search_layout.addStretch()
        layout.addLayout(search_layout)
        
        # Results tabs
        self.search_tabs = QTabWidget()
        
        # Guest tab
        guest_tab = QWidget()
        guest_layout = QGridLayout(guest_tab)
        self.search_guest_fields = {}
        
        labels = ["Booking ID", "Guest Name", "Address", "Mobile", "Email", "ID Proof Type", "ID Proof Number"]
        for i, label in enumerate(labels):
            guest_layout.addWidget(QLabel(label), i, 0)
            entry = QLineEdit()
            entry.setReadOnly(True)
            guest_layout.addWidget(entry, i, 1)
            self.search_guest_fields[label.lower().replace(" ", "_")] = entry
        
        self.search_tabs.addTab(guest_tab, "Guest Details")
        
        # Hotel tab
        hotel_tab = QWidget()
        hotel_layout = QGridLayout(hotel_tab)
        self.search_hotel_fields = {}
        
        hotel_labels = ["Check-in Time", "Check-out Time", "Room No", "Booking Type", "Rooms Booked", "Booking Amount"]
        for i, label in enumerate(hotel_labels):
            hotel_layout.addWidget(QLabel(label), i, 0)
            entry = QLineEdit()
            entry.setReadOnly(True)
            hotel_layout.addWidget(entry, i, 1)
            key = label.lower().replace(" ", "_").replace("-", "_")
            self.search_hotel_fields[key] = entry
        
        self.search_tabs.addTab(hotel_tab, "Hotel Details")
        
        # Images tab
        images_tab = QWidget()
        images_layout = QHBoxLayout(images_tab)
        self.image_labels = []
        for i in range(3):
            img_label = QLabel()
            img_label.setFixedSize(200, 200)
            img_label.setStyleSheet("background-color: #ddd; border: 1px solid #ccc;")
            img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            images_layout.addWidget(img_label)
            self.image_labels.append(img_label)
        
        self.search_tabs.addTab(images_tab, "Guest Images")
        layout.addWidget(self.search_tabs)
        
        # Action buttons
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        self.checkout_btn = QPushButton("Check Out Guest")
        self.checkout_btn.setStyleSheet("background-color: #2ecc71; color: white; padding: 10px;")
        self.checkout_btn.clicked.connect(self.check_out_guest)
        self.checkout_btn.setEnabled(False)
        btn_layout.addWidget(self.checkout_btn)
        
        self.delete_btn = QPushButton("Delete Booking")
        self.delete_btn.setStyleSheet("background-color: #e74c3c; color: white; padding: 10px;")
        self.delete_btn.clicked.connect(self.delete_booking)
        self.delete_btn.setEnabled(False)
        btn_layout.addWidget(self.delete_btn)
        
        layout.addLayout(btn_layout)
        
        self.pages["search"] = page
        self.content_layout.addWidget(page)
    
    def search_booking(self):
        booking_id = self.search_input.text().strip()
        if not booking_id:
            QMessageBox.warning(self, "Warning", "Please enter a Booking ID")
            return
        
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM bookings WHERE booking_id = ?", (booking_id,))
            booking = cursor.fetchone()
            conn.close()
            
            if not booking:
                QMessageBox.information(self, "Not Found", "No booking found with that ID")
                self.checkout_btn.setEnabled(False)
                self.delete_btn.setEnabled(False)
                return
            
            # Populate fields
            self.search_guest_fields["booking_id"].setText(str(booking[1] or ""))
            self.search_guest_fields["guest_name"].setText(str(booking[2] or ""))
            self.search_guest_fields["address"].setText(str(booking[3] or ""))
            self.search_guest_fields["mobile"].setText(str(booking[4] or ""))
            self.search_guest_fields["email"].setText(str(booking[10] or ""))
            self.search_guest_fields["id_proof_type"].setText(str(booking[11] or ""))
            self.search_guest_fields["id_proof_number"].setText(str(booking[12] or ""))
            
            self.search_hotel_fields["check_in_time"].setText(str(booking[13] or ""))
            self.search_hotel_fields["check_out_time"].setText(str(booking[14] or ""))
            self.search_hotel_fields["room_no"].setText(str(booking[26] or ""))
            self.search_hotel_fields["booking_type"].setText(str(booking[17] or ""))
            self.search_hotel_fields["rooms_booked"].setText(str(booking[18] or ""))
            self.search_hotel_fields["booking_amount"].setText(str(booking[22] or ""))
            
            # Images
            image_paths = [booking[28], booking[29], booking[30]] if len(booking) > 28 else [None, None, None]
            for label, path in zip(self.image_labels, image_paths):
                if path and os.path.exists(path):
                    pixmap = QPixmap(path).scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio)
                    label.setPixmap(pixmap)
                else:
                    label.clear()
                    label.setText("No Image")
            
            self.checkout_btn.setEnabled(not booking[14])
            self.delete_btn.setEnabled(True)
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Search failed: {str(e)}")
    
    def check_out_guest(self):
        booking_id = self.search_input.text().strip()
        if not booking_id:
            return
        
        staff_name, ok = QInputDialog.getText(self, "Check Out", "Enter your name:")
        if not ok or not staff_name:
            return
        
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            checkout_time = datetime.now().strftime("%Y-%m-%d %H:%M")
            cursor.execute("UPDATE bookings SET checkout_time = ?, checked_out_by = ? WHERE booking_id = ?",
                          (checkout_time, staff_name, booking_id))
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", f"Guest checked out at {checkout_time}")
            self.search_booking()
            self.load_report_data()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Check out failed: {str(e)}")
    
    def delete_booking(self):
        booking_id = self.search_input.text().strip()
        if not booking_id:
            return
        
        reply = QMessageBox.question(self, "Confirm", f"Delete booking {booking_id}?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        if reply != QMessageBox.StandardButton.Yes:
            return
        
        try:
            conn = sqlite3.connect('hotel_booking_again.db')
            cursor = conn.cursor()
            cursor.execute("DELETE FROM bookings WHERE booking_id = ?", (booking_id,))
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", "Booking deleted")
            self.search_input.clear()
            for field in self.search_guest_fields.values():
                field.clear()
            for field in self.search_hotel_fields.values():
                field.clear()
            for label in self.image_labels:
                label.clear()
            
            self.checkout_btn.setEnabled(False)
            self.delete_btn.setEnabled(False)
            self.load_report_data()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Delete failed: {str(e)}")
    
    def save_booking(self):
        name = self.guest_fields['name'].text()
        mobile = self.guest_fields['mobile'].text()
        
        if not name:
            QMessageBox.warning(self, "Error", "Guest name is required!")
            return
        if not mobile:
            QMessageBox.warning(self, "Error", "Mobile number is required!")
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
                self.guest_fields['booking_id'].text(),
                name,
                self.guest_fields['address'].text(),
                mobile,
                self.guest_fields['second_guest_name'].text(),
                self.guest_fields['second_guest_address'].text(),
                self.guest_fields['second_guest_mobile'].text(),
                self.guest_fields['second_guest_nos'].text(),
                self.guest_fields['vehicle_no'].text(),
                self.guest_fields['email'].text(),
                self.id_proof_combo.currentText(),
                self.guest_fields['id_proof_number'].text(),
                self.checkin_edit.text(),
                self.hotel_fields['checked_in_by'].text(),
                self.booking_type_combo.currentText(),
                int(self.hotel_fields['rooms_booked'].text() or 0),
                int(self.hotel_fields['nights_booked'].text() or 0),
                int(self.hotel_fields['guests_count'].text() or 0),
                self.purpose_combo.currentText(),
                float(self.hotel_fields['booking_amount'].text() or 0),
                self.payment_method_combo.currentText(),
                self.hotel_fields['collected_by'].text(),
                self.payment_account_combo.currentText(),
                self.hotel_fields['room_no'].text(),
                self.hotel_fields['fb_details'].text(),
                self.form_data.get('image_path1'),
                self.form_data.get('image_path2'),
                self.form_data.get('image_path3')
            ))
            
            conn.commit()
            conn.close()
            
            QMessageBox.information(self, "Success", "Booking saved!")
            
            # Clear form
            for field in self.guest_fields.values():
                field.clear()
            for field in self.hotel_fields.values():
                if isinstance(field, QLineEdit):
                    field.clear()
            
            self.hotel_fields['rooms_booked'].setText("1")
            self.hotel_fields['nights_booked'].setText("1")
            self.hotel_fields['guests_count'].setText("1")
            self.hotel_fields['booking_amount'].setText("0.00")
            self.checkin_edit.setText(datetime.now().strftime("%Y-%m-%d %H:%M"))
            
            self.webcam1.stop_webcam()
            self.webcam2.stop_webcam()
            self.webcam3.stop_webcam()
            
            self.form_data = {'image_path1': None, 'image_path2': None, 'image_path3': None}
            self.load_report_data()
            self.update_dashboard()
            
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Save failed: {str(e)}")


class SplashScreen(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint)
        self.setFixedSize(400, 250)
        self.setStyleSheet("background-color: #2c3e50;")
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        title = QLabel("Hotel Booking System")
        title.setStyleSheet("color: white; font-size: 20px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        self.progress = QProgressBar()
        self.progress.setFixedWidth(200)
        self.progress.setStyleSheet("QProgressBar { border: none; background: #34495e; } QProgressBar::chunk { background: #3498db; }")
        layout.addWidget(self.progress, alignment=Qt.AlignmentFlag.AlignCenter)
        
        loading = QLabel("Loading...")
        loading.setStyleSheet("color: white;")
        loading.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(loading)
        
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_progress)
        self.progress_value = 0
        self.timer.start(20)
        
        # Center on screen
        screen = QApplication.primaryScreen().geometry()
        self.move((screen.width() - 400) // 2, (screen.height() - 250) // 2)
    
    def update_progress(self):
        self.progress_value += 2
        self.progress.setValue(self.progress_value)
        if self.progress_value >= 100:
            self.timer.stop()
            self.launch_main()
    
    def launch_main(self):
        self.main_window = HotelBookingSystem()
        self.main_window.show()
        self.close()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    splash = SplashScreen()
    splash.show()
    sys.exit(app.exec())