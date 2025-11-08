import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os

# --- Constants ---
CSV_FILE = 'clients.csv'
SOLAR_RATE_PER_KWH = 0.05  # $0.05 per kWh
COMMERCIAL_RATE_PER_KWH = 0.12 # $0.12 per kWh
SUBSIDY_RATES = {
    "Textile": 0.05,        # 5% subsidy
    "Manufacturing": 0.08,  # 8% subsidy
    "IT": 0.03,             # 3% subsidy
    "Default": 0.01         # 1% for any other type
}

# --- Helper Function to Prevent Crashes ---
def safe_float(value, default=0.0):
    """Safely converts a value to float. Returns default on any error."""
    try:
        if not value:
            return default
        return float(value)
    except (ValueError, TypeError):
        return default

# --- CSV Database Helper Functions (Unchanged) ---

def read_all_clients():
    if not os.path.exists(CSV_FILE):
        messagebox.showerror("Fatal Error", f"{CSV_FILE} not found!\nPlease create it in the same directory.")
        return []
    clients = []
    try:
        with open(CSV_FILE, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                clients.append(row)
    except Exception as e:
        messagebox.showerror("Read Error", f"Failed to read {CSV_FILE}: {e}")
    return clients

def write_all_clients(clients_data):
    if not clients_data:
        return 
    try:
        fieldnames = clients_data[0].keys()
        with open(CSV_FILE, mode='w', encoding='utf-8', newline='') as file:
            writer = csv.DictWriter(file, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(clients_data)
    except Exception as e:
        messagebox.showerror("Write Error", f"Failed to write to {CSV_FILE}: {e}")

def get_client_data(client_id):
    clients = read_all_clients()
    for client in clients:
        if client['client_id'] == client_id:
            return client
    return None

def save_client_updates(client_id, updates_dict):
    clients = read_all_clients()
    client_found = False
    for i, client in enumerate(clients):
        if client['client_id'] == client_id:
            clients[i].update(updates_dict) 
            client_found = True
            break
    if client_found:
        write_all_clients(clients)
    else:
        messagebox.showerror("Error", "Could not save updates. Client ID not found.")

# --- Main Application Class (HEAVILY UPDATED) ---

class ElectricityApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Client Access Portal")
        self.root.geometry("450x550") 
        self.root.configure(bg='#f0f0f0') # Light grey background
        self.current_client_id = None
        
        # Frames for switching views
        self.login_frame = None
        self.dashboard_frame = None
        
        # --- Style Configuration ---
        self.style = ttk.Style(self.root)
        try:
            self.style.theme_use('clam') 
        except tk.TclError:
            self.style.theme_use('default')

        # --- Define ALL custom styles ---
        # Backgrounds
        self.style.configure('TFrame', background='#f0f0f0') 
        self.style.configure('Dashboard.TFrame', background='#ffffff') # White card

        # Labels (for grey backgrounds)
        self.style.configure("TLabel", font=("Helvetica", 11), background="#f0f0f0")
        self.style.configure("Bold.TLabel", font=("Helvetica", 11, "bold"), background="#f0f0f0")
        self.style.configure("Small.TLabel", font=("Helvetica", 9, "italic"), background="#f0f0f0")
        
        # Labels (for white backgrounds)
        self.style.configure("White.TLabel", font=("Helvetica", 11), background="#ffffff")
        self.style.configure("White.Bold.TLabel", font=("Helvetica", 11, "bold"), background="#ffffff")
        self.style.configure("White.Small.TLabel", font=("Helvetica", 9, "italic"), background="#ffffff")
        self.style.configure("Header.TLabel", font=("Helvetica", 20, "bold"), 
                             background="#ffffff", foreground="#003366") 
        self.style.configure("Subheader.TLabel", font=("Helvetica", 12), 
                             background="#ffffff")
        self.style.configure("Logo.TLabel", font=("Helvetica", 36, "bold"),
                             background="#ffffff", foreground="#f39c12") 
        
        # Login Screen Styles
        self.style.configure("Login.TLabel", font=("Helvetica", 12), background="#ffffff")
        self.style.configure("Login.TEntry", font=("Helvetica", 14), padding=5)
        self.style.configure("Login.TButton", font=("Helvetica", 14, "bold"), padding=10)

        # Dashboard Buttons
        self.style.configure("TButton", 
                             font=("Helvetica", 12, "bold"), 
                             padding=(20, 10), 
                             width=25,
                             foreground="#004a99")
        self.style.map("TButton",
                       background=[('active', '#e0e0e0'), ('hover', '#f5f5f5')],
                       foreground=[('active', '#003366')])
        
        self.style.configure("SignOut.TButton", 
                             font=("Helvetica", 11, "bold"), 
                             padding=(10, 5), 
                             width=15,
                             foreground="#c0392b") 
        self.style.map("SignOut.TButton",
                       background=[('active', '#e0e0e0'), ('hover', '#f5f5f5')])

        # Child Window Buttons
        self.style.configure("Child.TButton", 
                             font=("Helvetica", 10, "bold"), 
                             padding=(10, 5), 
                             width=18,
                             foreground="#004a99")
        self.style.map("Child.TButton",
                       background=[('active', '#e0e0e0'), ('hover', '#f5f5f5')],
                       foreground=[('active', '#003366')])

        # Start the app by showing the login screen
        self.show_login_frame()

    def show_login_frame(self):
        """Builds the login UI directly on the main window."""
        self.login_frame = ttk.Frame(self.root, padding="20 40 20 40", style='Dashboard.TFrame')
        self.login_frame.pack(expand=True, fill="none", pady=20, padx=20)
        
        ttk.Label(self.login_frame, text="⚡", style="Logo.TLabel").pack(pady=(0, 10))
        ttk.Label(self.login_frame, text="Client Portal Login", style="Header.TLabel").pack(pady=(5, 20))
        
        # Client ID
        ttk.Label(self.login_frame, text="Client ID", style="Login.TLabel").pack(fill='x', pady=(10,0))
        self.client_id_entry = ttk.Entry(self.login_frame, style="Login.TEntry", width=25)
        self.client_id_entry.pack(fill='x', pady=5)
        
        # Password
        ttk.Label(self.login_frame, text="Password", style="Login.TLabel").pack(fill='x', pady=(10,0))
        self.password_entry = ttk.Entry(self.login_frame, show="*", style="Login.TEntry", width=25)
        self.password_entry.pack(fill='x', pady=5)
        
        # Login Button
        login_button = ttk.Button(self.login_frame, text="Login", command=self.check_login, 
                                  style="Login.TButton") 
        login_button.pack(pady=25, fill='x')
        
        # Set focus and bind Enter key
        self.client_id_entry.focus()
        self.root.bind('<Return>', lambda event: self.check_login())

    def check_login(self):
        """Verifies credentials and switches to dashboard view."""
        client_id = self.client_id_entry.get()
        password = self.password_entry.get()
        
        client_data = get_client_data(client_id)

        if client_data and client_data["password"] == password:
            self.current_client_id = client_id
            
            # Unbind enter key from login
            self.root.unbind('<Return>')
            
            # Destroy login frame and show dashboard
            if self.login_frame:
                self.login_frame.destroy()
                self.login_frame = None
                
            self.show_main_menu() 
        else:
            messagebox.showerror("Login Failed", "Invalid Client ID or Password.")
            self.password_entry.delete(0, tk.END)

    def show_main_menu(self):
        """Shows the main dashboard after successful login."""
        client_data = get_client_data(self.current_client_id)
        
        self.dashboard_frame = ttk.Frame(self.root, padding="20 30 20 30", style='Dashboard.TFrame')
        self.dashboard_frame.pack(expand=True, fill="none", pady=20, padx=20)

        ttk.Label(self.dashboard_frame, text="⚡", style="Logo.TLabel").pack(pady=(0, 0))

        ttk.Label(self.dashboard_frame, text=f"Welcome, {client_data['name']}!", 
                  style="Header.TLabel").pack(pady=(5, 10))
        
        ttk.Label(self.dashboard_frame, text="What would you like to do today?", 
                  style="Subheader.TLabel").pack(pady=(0, 25))
        
        btn_bill = ttk.Button(self.dashboard_frame, text="🧾  View Bill & Pay", 
                              command=self.open_bill_window)
        btn_bill.pack(pady=8, fill='x')

        btn_solar = ttk.Button(self.dashboard_frame, text="☀️  Sell Solar Energy", 
                               command=self.open_solar_window)
        btn_solar.pack(pady=8, fill='x')
        
        btn_comm = ttk.Button(self.dashboard_frame, text="🏭  Commercial Services", 
                              command=self.open_commercial_window)
        btn_comm.pack(pady=8, fill='x')

        btn_acct = ttk.Button(self.dashboard_frame, text="⚙️  Manage Account", 
                              command=self.open_account_window)
        btn_acct.pack(pady=8, fill='x')

        ttk.Separator(self.dashboard_frame, orient='horizontal').pack(fill='x', pady=(20, 15))
        
        btn_signout = ttk.Button(self.dashboard_frame, text="🚪 Sign Out", 
                                 style="SignOut.TButton",
                                 command=self.sign_out)
        btn_signout.pack(pady=5)
    
    # --- Menu 1: View Bill & Pay (UPDATED UI) ---
    def open_bill_window(self):
        client_data = get_client_data(self.current_client_id)
        
        win = tk.Toplevel(self.root)
        win.title("View Bill & Consumption")
        win.configure(bg="#f0f0f0")
        
        frame = ttk.Frame(win, padding="20", style='Dashboard.TFrame')
        frame.pack(expand=True, fill="both", padx=10, pady=10)

        ttk.Label(frame, text="Your Electricity Bill", style="Header.TLabel").grid(row=0, column=0, columnspan=2, pady=(0, 15))

        bill_amt = safe_float(client_data.get('bill_amount', 0))

        details = [
            ("Client Name:", client_data['name']),
            ("Address:", client_data['address']),
            ("Meter ID:", client_data['meter_id']),
            ("Consumption:", f"{client_data.get('consumption_kwh', 'N/A')} kWh"),
            ("Due Date:", client_data.get('due_date', 'N/A')),
            ("Amount Due:", f"${bill_amt:.2f}")
        ]

        for i, (label, value) in enumerate(details):
            ttk.Label(frame, text=label, style="White.Bold.TLabel").grid(row=i+1, column=0, sticky="w", padx=5, pady=5)
            ttk.Label(frame, text=value, wraplength=200, style="White.TLabel").grid(row=i+1, column=1, sticky="w", padx=5, pady=5)
        
        pay_button = ttk.Button(frame, text="Pay Bill Now", style="Child.TButton",
                                command=lambda: self.open_pay_window(bill_amt, "Personal Bill", win))
        pay_button.grid(row=len(details)+1, column=0, columnspan=2, pady=20)

    # --- Payment Window (UPDATED UI) ---
    def open_pay_window(self, amount, title, parent_window):
        win = tk.Toplevel(self.root)
        win.title("Make Payment")
        win.geometry("350x220")
        win.configure(bg="#f0f0f0")
        
        win.transient(parent_window)
        win.grab_set()
        
        frame = ttk.Frame(win, padding="20", style='Dashboard.TFrame')
        frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        amount_float = safe_float(amount)

        ttk.Label(frame, text=f"Payment for: {title}", style="White.Bold.TLabel").pack(pady=(0, 10))
        ttk.Label(frame, text=f"Amount: ${amount_float:.2f}", font=("Helvetica", 14), background="#ffffff").pack(pady=5)
        
        ttk.Label(frame, text="This is a simulation.\nNo real payment will be processed.", 
                  style="White.Small.TLabel", justify="center").pack(pady=10)
        
        def on_confirm():
            messagebox.showinfo("Payment Successful", f"Payment of ${amount_float:.2f} was successful.", parent=win)
            win.destroy()

        confirm_button = ttk.Button(frame, text="Confirm Payment", style="Child.TButton", command=on_confirm)
        confirm_button.pack(pady=10)

    # --- Menu 2: Sell Solar (UPDATED UI) ---
    def open_solar_window(self):
        win = tk.Toplevel(self.root)
        win.title("Sell Solar Energy")
        win.geometry("450x280")
        win.configure(bg="#f0f0f0")
        
        frame = ttk.Frame(win, padding="20", style='Dashboard.TFrame')
        frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        ttk.Label(frame, text="Sell Your Solar Energy", style="Header.TLabel").pack(pady=(0, 10))
        ttk.Label(frame, text="You must have a valid Solar ID registered with the electricity board.", 
                  wraplength=400, justify="center", style="White.TLabel").pack(pady=5)
        ttk.Label(frame, text="If you do not have one, please contact us in person.", 
                  style="White.Small.TLabel", justify="center").pack(pady=(0, 15))
        
        entry_frame = ttk.Frame(frame, style='Dashboard.TFrame')
        entry_frame.pack(pady=10)
        
        ttk.Label(entry_frame, text="Enter Your Solar ID:", style="White.TLabel").pack(side="left", padx=5)
        self.solar_id_entry = ttk.Entry(entry_frame)
        self.solar_id_entry.pack(side="left", padx=5)
        
        verify_button = ttk.Button(frame, text="Verify ID", style="Child.TButton", command=self.verify_solar_id)
        verify_button.pack(pady=10)
        
    def verify_solar_id(self):
        solar_id = self.solar_id_entry.get()
        client_data = get_client_data(self.current_client_id)
        
        if client_data and client_data['solar_id'] == solar_id and solar_id != "":
            self.open_solar_sell_window(self.solar_id_entry.master)
        else:
            messagebox.showerror("Invalid ID", "The Solar ID is invalid or not associated with your account.", parent=self.solar_id_entry.master)

    # --- Solar Sell Window (UPDATED UI) ---
    def open_solar_sell_window(self, parent_window):
        win = tk.Toplevel(self.root)
        win.title("Solar Sell Portal")
        win.geometry("450x400")
        win.configure(bg="#f0f0f0")
        
        win.transient(parent_window)
        win.grab_set()
        
        frame = ttk.Frame(win, padding="20", style='Dashboard.TFrame')
        frame.pack(expand=True, fill="both", padx=10, pady=10)

        ttk.Label(frame, text="Sell Energy", style="Header.TLabel").pack(pady=(0, 10))
        ttk.Label(frame, text=f"Current rate: ${SOLAR_RATE_PER_KWH:.2f} per kWh", style="White.TLabel").pack(pady=5)

        entry_frame = ttk.Frame(frame, style='Dashboard.TFrame')
        entry_frame.pack(pady=15)
        ttk.Label(entry_frame, text="Enter kWh to sell:", style="White.TLabel").pack(side="left", padx=5)
        kwh_sell_entry = ttk.Entry(entry_frame, width=10)
        kwh_sell_entry.pack(side="left", padx=5)
        
        solar_credit_label = ttk.Label(frame, text="Total Credit: $0.00", font=("Helvetica", 12, "bold"), background="#ffffff")
        solar_credit_label.pack(pady=5)
        
        def calculate_solar_credit():
            kwh = safe_float(kwh_sell_entry.get(), default=-1.0)
            if kwh < 0:
                messagebox.showerror("Input Error", "Please enter a valid positive number for kWh.", parent=win)
            else:
                credit = kwh * SOLAR_RATE_PER_KWH
                solar_credit_label.config(text=f"Total Credit: ${credit:.2f}")

        calc_button = ttk.Button(frame, text="Calculate Credit", style="Child.TButton", command=calculate_solar_credit)
        calc_button.pack(pady=5)
        
        ttk.Label(frame, text="Sample Credit Rates", style="White.Bold.TLabel").pack(pady=(15, 5))
        
        # Style the Treeview
        tv_style = ttk.Style()
        tv_style.configure("Treeview.Heading", font=("Helvetica", 10, "bold"))
        tv_style.configure("Treeview", font=("Helvetica", 10), rowheight=25)

        cols = ('kWh', 'Credit')
        tree = ttk.Treeview(frame, columns=cols, show='headings', height=5)
        tree.heading('kWh', text='Energy (kWh)')
        tree.heading('Credit', text='Credit ($)')
        tree.column("kWh", width=100, anchor="center")
        tree.column("Credit", width=100, anchor="center")
        
        for kwh in [50, 100, 150, 200, 500]:
            credit = kwh * SOLAR_RATE_PER_KWH
            tree.insert("", "end", values=(kwh, f"${credit:.2f}"))
        tree.pack()

    # --- Menu 3: Commercial Services (UPDATED UI) ---
    def open_commercial_window(self):
        win = tk.Toplevel(self.root)
        win.title("Commercial Services")
        win.geometry("450x450")
        win.configure(bg="#f0f0f0")
        
        frame = ttk.Frame(win, padding="20", style='Dashboard.TFrame')
        frame.pack(expand=True, fill="both", padx=10, pady=10)
        
        ttk.Label(frame, text="Commercial Accounts", style="Header.TLabel").pack(pady=(0, 10))
        ttk.Label(frame, text="Industry Subsidy Rates", style="White.Bold.TLabel").pack(pady=(10, 5))
        
        # Style Treeview
        tv_style = ttk.Style()
        tv_style.configure("Treeview.Heading", font=("Helvetica", 10, "bold"))
        tv_style.configure("Treeview", font=("Helvetica", 10), rowheight=25)
        
        cols = ('Industry', 'Subsidy')
        tree = ttk.Treeview(frame, columns=cols, show='headings', height=len(SUBSIDY_RATES))
        tree.heading('Industry', text='Industry Type')
        tree.heading('Subsidy', text='Subsidy Rate')
        tree.column("Industry", width=150, anchor="w")
        tree.column("Subsidy", width=100, anchor="center")
        
        for industry, rate in SUBSIDY_RATES.items():
            tree.insert("", "end", values=(industry, f"{rate*100:.0f}%"))
        tree.pack(pady=10)

        entry_frame = ttk.Frame(frame, style='Dashboard.TFrame')
        entry_frame.pack(pady=10)
        
        ttk.Label(entry_frame, text="Enter Your Company ID:", style="White.TLabel").pack(side="left", padx=5)
        self.company_id_entry = ttk.Entry(entry_frame)
        self.company_id_entry.pack(side="left", padx=5)
        
        verify_button = ttk.Button(frame, text="Verify ID", style="Child.TButton", command=self.verify_company_id)
        verify_button.pack(pady=10)
        
    def verify_company_id(self):
        company_id = self.company_id_entry.get()
        client_data = get_client_data(self.current_client_id)
        
        if client_data and client_data['company_id'] == company_id and company_id != "":
            self.open_commercial_bill_window(client_data, self.company_id_entry.master)
        else:
            messagebox.showerror("Invalid ID", "The Company ID is invalid or not associated with your account.", parent=self.company_id_entry.master)

    # --- Commercial Bill Window (UPDATED UI) ---
    def open_commercial_bill_window(self, client_data, parent_window):
        win = tk.Toplevel(self.root)
        win.title("Commercial Bill")
        win.configure(bg="#f0f0f0")
        
        win.transient(parent_window)
        win.grab_set()

        frame = ttk.Frame(win, padding="20", style='Dashboard.TFrame')
        frame.pack(expand=True, fill="both", padx=10, pady=10)

        ttk.Label(frame, text="Commercial Bill Details", style="Header.TLabel").grid(row=0, column=0, columnspan=2, pady=(0, 15))

        consumption = safe_float(client_data.get('company_consumption_kwh', 0))
        industry = client_data.get('industry_type', 'Default')
        subsidy_rate = SUBSIDY_RATES.get(industry, SUBSIDY_RATES['Default'])
        
        base_bill = consumption * COMMERCIAL_RATE_PER_KWH
        subsidy_amount = base_bill * subsidy_rate
        final_bill = base_bill - subsidy_amount
        
        details = [
            ("Company Name:", client_data['name']),
            ("Industry Type:", industry),
            ("Consumption:", f"{consumption:,.0f} kWh"),
            ("Base Bill:", f"${base_bill:,.2f}"),
            ("Subsidy ("+f"{subsidy_rate*100:.0f}%):", f"- ${subsidy_amount:,.2f}"),
            ("FINAL BILL:", f"${final_bill:,.2f}")
        ]

        for i, (label, value) in enumerate(details):
            ttk.Label(frame, text=label, style="White.Bold.TLabel").grid(row=i+1, column=0, sticky="w", padx=5, pady=5)
            ttk.Label(frame, text=value, style="White.TLabel").grid(row=i+1, column=1, sticky="w", padx=5, pady=5)
        
        pay_button = ttk.Button(frame, text="Pay Commercial Bill", style="Child.TButton",
                                command=lambda: self.open_pay_window(final_bill, "Commercial Bill", win))
        pay_button.grid(row=len(details)+1, column=0, columnspan=2, pady=20)

    # --- Menu 4: Account Management (UPDATED UI) ---
    def open_account_window(self):
        self.account_win = tk.Toplevel(self.root)
        self.account_win.title("Account Management")
        self.account_win.configure(bg="#f0f0f0")
        
        # Style for Notebook and Tabs
        s = ttk.Style()
        s.configure('TNotebook', background='#f0f0f0', borderwidth=0)
        s.configure('TNotebook.Tab', padding=(10, 5), font=("Helvetica", 10, "bold"), background="#f0f0f0")
        s.map("TNotebook.Tab",
              background=[("selected", "#ffffff"), ('!selected', '#f0f0f0')],
              foreground=[("selected", "#003366"), ('!selected', '#555555')])
        s.configure('TNotebook.Frame', background='#ffffff', borderwidth=1) # Frame for tabs

        notebook = ttk.Notebook(self.account_win)
        
        # --- Tab 1 ---
        info_frame = ttk.Frame(notebook, padding="20", style='Dashboard.TFrame')
        notebook.add(info_frame, text='Update Information')
        
        client_data = get_client_data(self.current_client_id)
        
        ttk.Label(info_frame, text="Name:", style="White.Bold.TLabel").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.name_entry = ttk.Entry(info_frame, width=40)
        self.name_entry.insert(0, client_data['name'])
        self.name_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(info_frame, text="Address:", style="White.Bold.TLabel").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.address_entry = ttk.Entry(info_frame, width=40)
        self.address_entry.insert(0, client_data['address'])
        self.address_entry.grid(row=1, column=1, padx=5, pady=5)
        
        save_info_btn = ttk.Button(info_frame, text="Save Info Changes", style="Child.TButton", command=self.update_info)
        save_info_btn.grid(row=2, column=0, columnspan=2, pady=15)

        # --- Tab 2 ---
        pass_frame = ttk.Frame(notebook, padding="20", style='Dashboard.TFrame')
        notebook.add(pass_frame, text='Change Password')
        
        ttk.Label(pass_frame, text="Old Password:", style="White.Bold.TLabel").grid(row=0, column=0, padx=5, pady=5, sticky="w")
        self.old_pass_entry = ttk.Entry(pass_frame, show="*")
        self.old_pass_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(pass_frame, text="New Password:", style="White.Bold.TLabel").grid(row=1, column=0, padx=5, pady=5, sticky="w")
        self.new_pass_entry = ttk.Entry(pass_frame, show="*")
        self.new_pass_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(pass_frame, text="Confirm New:", style="White.Bold.TLabel").grid(row=2, column=0, padx=5, pady=5, sticky="w")
        self.confirm_pass_entry = ttk.Entry(pass_frame, show="*")
        self.confirm_pass_entry.grid(row=2, column=1, padx=5, pady=5)
        
        save_pass_btn = ttk.Button(pass_frame, text="Update Password", style="Child.TButton", command=self.update_password)
        save_pass_btn.grid(row=3, column=0, columnspan=2, pady=15)

        notebook.pack(expand=True, fill="both", padx=10, pady=10)

    def update_info(self):
        """Saves new name and address to the CSV."""
        new_name = self.name_entry.get()
        new_address = self.address_entry.get()
        
        if not new_name or not new_address:
            messagebox.showerror("Error", "Fields cannot be empty.", parent=self.account_win)
            return
            
        updates = {"name": new_name, "address": new_address}
        save_client_updates(self.current_client_id, updates)
        messagebox.showinfo("Success", "Information updated successfully.\nThe welcome message will update on next login.", parent=self.account_win)
        self.account_win.destroy()

    def update_password(self):
        """Validates and saves a new password to the CSV."""
        old_pass = self.old_pass_entry.get()
        new_pass = self.new_pass_entry.get()
        confirm_pass = self.confirm_pass_entry.get()
        
        client_data = get_client_data(self.current_client_id)
        
        if old_pass != client_data['password']:
            messagebox.showerror("Error", "Old password incorrect.", parent=self.account_win)
            return
            
        if not new_pass:
            messagebox.showerror("Error", "New password cannot be empty.", parent=self.account_win)
            return
            
        if new_pass != confirm_pass:
            messagebox.showerror("Error", "New passwords do not match.", parent=self.account_win)
            return

        save_client_updates(self.current_client_id, {"password": new_pass})
        messagebox.showinfo("Success", "Password updated successfully.\nYou will need it for your next login.", parent=self.account_win)
        self.account_win.destroy()

    def sign_out(self):
        """Signs out, destroys dashboard, and shows login frame."""
        # Destroy the dashboard frame
        if self.dashboard_frame:
            self.dashboard_frame.destroy()
            self.dashboard_frame = None
        
        self.current_client_id = None
        # Re-create the login frame
        self.show_login_frame()


# --- This is the part that starts the app ---
if __name__ == "__main__":
    root = tk.Tk()
    app = ElectricityApp(root)
    root.mainloop()
