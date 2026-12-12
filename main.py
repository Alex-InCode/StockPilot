import tkinter as tk
from tkinter import ttk, messagebox
import customtkinter as ctk

from database import db
from core import services

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG = "#0B1120"
SIDEBAR = "#111B2E"
CARD = "#17243A"
ACCENT = "#3478F6"
TEXT = "#F1F5F9"
MUTED = "#94A3B8"
GREEN = "#22C55E"
ORANGE = "#F59E0B"
RED = "#EF4444"


def money(value):
    return f"TZS {int(value):,}"


class StockPilot(ctk.CTk):
    def __init__(self):
        super().__init__()
        db.initialize_db()
        self.title("StockPilot | Inventory Management")
        self.geometry("1200x750")
        self.minsize(1000, 650)
        self.configure(fg_color=BG)
        self.inventory_table = None
        self.create_layout()
        self.show_dashboard()

    def create_layout(self):
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color=SIDEBAR)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)
        self.main_area = ctk.CTkFrame(self, fg_color=BG, corner_radius=0)
        self.main_area.pack(side="right", fill="both", expand=True)
        self.create_sidebar()
        header = ctk.CTkFrame(self.main_area, height=65, fg_color=SIDEBAR, corner_radius=0)
        header.pack(fill="x")
        header.pack_propagate(False)
        ctk.CTkLabel(header, text="Inventory Management",
                     font=("Arial", 16, "bold"), text_color=TEXT).pack(side="left", padx=25)
        ctk.CTkLabel(header, text="TZS  |  Local Workspace",
                     font=("Arial", 12), text_color=MUTED).pack(side="right", padx=25)
        self.content = ctk.CTkFrame(self.main_area, fg_color=BG, corner_radius=0)
        self.content.pack(fill="both", expand=True, padx=25, pady=15)

    def create_sidebar(self):
        ctk.CTkLabel(self.sidebar, text="StockPilot", font=("Arial", 25, "bold"),
                     text_color=TEXT).pack(pady=(30, 5))
        ctk.CTkLabel(self.sidebar, text="INVENTORY SYSTEM", font=("Arial", 10),
                     text_color=MUTED).pack(pady=(0, 35))
        self.nav_buttons = {}
        for name, command in [
            ("Dashboard", self.show_dashboard), ("Inventory", self.show_inventory),
            ("Sales", self.show_sales), ("Restock", self.show_restock),
            ("Settings", self.show_settings)
        ]:
            button = ctk.CTkButton(
                self.sidebar, text=f"   {name}", command=command, anchor="w",
                height=43, corner_radius=8, fg_color="transparent",
                hover_color="#24334B", text_color=TEXT, font=("Arial", 14)
            )
            button.pack(fill="x", padx=15, pady=4)
            self.nav_buttons[name] = button
        footer = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        footer.pack(side="bottom", fill="x", padx=15, pady=20)
        ctk.CTkLabel(footer, text="StockPilot v1.0", text_color=MUTED,
                     font=("Arial", 11)).pack(anchor="w")
        ctk.CTkLabel(footer, text="Offline inventory workspace", text_color=MUTED,
                     font=("Arial", 10)).pack(anchor="w", pady=4)

    def clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def set_active(self, page):
        for name, button in self.nav_buttons.items():
            button.configure(fg_color=ACCENT if name == page else "transparent")

    def page_title(self, title, description):
        ctk.CTkLabel(self.content, text=title, font=("Arial", 26, "bold"),
                     text_color=TEXT).pack(anchor="w")
        ctk.CTkLabel(self.content, text=description, font=("Arial", 12),
                     text_color=MUTED).pack(anchor="w", pady=(3, 20))

    def notify(self, message, title="StockPilot"):
        messagebox.showinfo(title, message, parent=self)

    def show_error(self, error):
        messagebox.showerror("StockPilot", str(error), parent=self)

    def make_tree(self, parent, columns, headings, height=12):
        frame = ctk.CTkFrame(parent, fg_color=CARD, corner_radius=12)
        frame.pack(fill="both", expand=True, pady=8)
        tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
        for key, heading in zip(columns, headings):
            tree.heading(key, text=heading)
            tree.column(key, width=140, anchor="center")
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=CARD, foreground=TEXT,
                        fieldbackground=CARD, rowheight=34, borderwidth=0)
        style.configure("Treeview.Heading", background="#24334B",
                        foreground="#FFFFFF", font=("Arial", 10, "bold"), relief="flat")
        style.map("Treeview", background=[("selected", ACCENT)])
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=12)
        scrollbar.pack(side="right", fill="y", padx=(0, 10), pady=12)
        return tree

    def show_dashboard(self):
        self.clear_content()
        self.set_active("Dashboard")
        self.page_title("Dashboard", "Overview of your inventory and business activity.")
        stats = db.dashboard_stats()
        cards_data = [
            ("Product Types", f'{stats["product_types"]:,}', ACCENT),
            ("Stock Units", f'{stats["stock_units"]:,}', GREEN),
            ("Low Stock Items", f'{stats["low_stock"]:,}', ORANGE),
            ("Inventory Cost", money(stats["inventory_cost"]), ACCENT)
        ]
        cards = ctk.CTkFrame(self.content, fg_color="transparent")
        cards.pack(fill="x")
        for i, (title, value, color) in enumerate(cards_data):
            cards.grid_columnconfigure(i, weight=1)
            card = ctk.CTkFrame(cards, fg_color=CARD, corner_radius=12, height=110)
            card.grid(row=0, column=i, padx=6, sticky="ew")
            card.pack_propagate(False)
            ctk.CTkLabel(card, text=title, text_color=MUTED,
                         font=("Arial", 12)).pack(anchor="w", padx=15, pady=(17, 5))
            ctk.CTkLabel(card, text=value, text_color=color,
                         font=("Arial", 19, "bold")).pack(anchor="w", padx=15)
        lower = ctk.CTkFrame(self.content, fg_color="transparent")
        lower.pack(fill="both", expand=True, pady=18)
        lower.grid_columnconfigure(0, weight=2)
        lower.grid_columnconfigure(1, weight=1)
        lower.grid_rowconfigure(0, weight=1)
        recent = ctk.CTkFrame(lower, fg_color=CARD, corner_radius=12)
        recent.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        ctk.CTkLabel(recent, text="Recent Inventory", font=("Arial", 17, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=18, pady=15)
        tree = self.make_tree(recent, ("name", "price", "quantity", "status"),
                              ("Product", "Selling Price", "Quantity", "Status"), 8)
        for p in db.recent_products(8):
            status = "Low Stock" if p["quantity"] <= 5 else "In Stock"
            tree.insert("", "end", values=(p["name"], money(p["selling_price"]),
                                           p["quantity"], status))
        alerts = ctk.CTkFrame(lower, fg_color=CARD, corner_radius=12)
        alerts.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        ctk.CTkLabel(alerts, text="Stock Alerts", font=("Arial", 17, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=18, pady=15)
        low = db.low_stock_products()
        if not low:
            ctk.CTkLabel(alerts, text="No low-stock products.",
                         text_color=GREEN).pack(anchor="w", padx=15, pady=10)
        else:
            for p in low[:8]:
                ctk.CTkLabel(alerts, text=f'{p["name"]} — {p["quantity"]} left',
                             text_color=ORANGE).pack(anchor="w", padx=15, pady=7)
        ctk.CTkButton(alerts, text="View Inventory", command=self.show_inventory).pack(
            fill="x", padx=15, pady=18)

    def show_inventory(self):
        self.clear_content()
        self.set_active("Inventory")
        self.page_title("Inventory", "Manage and monitor your products.")
        toolbar = ctk.CTkFrame(self.content, fg_color="transparent")
        toolbar.pack(fill="x", pady=(0, 12))
        self.search_entry = ctk.CTkEntry(toolbar, placeholder_text="Search products...",
                                         width=250, height=38)
        self.search_entry.pack(side="left")
        ctk.CTkButton(toolbar, text="Search", width=90,
                      command=self.search_inventory).pack(side="left", padx=8)
        ctk.CTkButton(toolbar, text="Show All", width=90,
                      command=self.refresh_inventory).pack(side="left")
        ctk.CTkButton(toolbar, text="+ Add Product", width=130,
                      command=self.add_product_dialog).pack(side="right")
        ctk.CTkButton(toolbar, text="Delete Selected", width=130,
                      fg_color=RED, hover_color="#B91C1C",
                      command=self.delete_selected_product).pack(side="right", padx=8)
        ctk.CTkButton(toolbar, text="Edit Selected", width=120,
                      command=self.edit_selected_product).pack(side="right", padx=8)
        self.inventory_table = self.make_tree(
            self.content, ("id", "name", "buying", "selling", "quantity"),
            ("ID", "Product", "Buying Price", "Selling Price", "Quantity"), 15)
        self.inventory_table.column("id", width=55)
        self.refresh_inventory()

    def refresh_inventory(self, products=None):
        if not self.inventory_table or not self.inventory_table.winfo_exists():
            return
        for item in self.inventory_table.get_children():
            self.inventory_table.delete(item)
        for p in (db.get_products() if products is None else products):
            self.inventory_table.insert("", "end", values=(
                p["id"], p["name"], money(p["buying_price"]),
                money(p["selling_price"]), p["quantity"]
            ))

    def search_inventory(self):
        query = self.search_entry.get().strip()
        self.refresh_inventory(db.search_products(query) if query else db.get_products())

    def selected_product_id(self):
        selected = self.inventory_table.selection()
        if not selected:
            messagebox.showwarning("Select product", "Please select a product first.", parent=self)
            return None
        return int(self.inventory_table.item(selected[0])["values"][0])

    def product_dialog(self, existing=None):
        dialog = ctk.CTkToplevel(self)
        dialog.title("Edit Product" if existing else "Add Product")
        dialog.geometry("420x470")
        dialog.resizable(False, False)
        dialog.configure(fg_color=BG)
        dialog.transient(self)
        dialog.grab_set()
        ctk.CTkLabel(dialog, text="Edit Product" if existing else "Add New Product",
                     font=("Arial", 22, "bold"), text_color=TEXT).pack(pady=22)
        fields = {}
        labels = ["Product Name", "Buying Price (TZS)", "Selling Price (TZS)", "Quantity"]
        keys = ["name", "buying", "selling", "quantity"]
        defaults = [
            existing["name"] if existing else "",
            str(existing["buying_price"]) if existing else "",
            str(existing["selling_price"]) if existing else "",
            str(existing["quantity"]) if existing else ""
        ]
        for label, key, default in zip(labels, keys, defaults):
            entry = ctk.CTkEntry(dialog, placeholder_text=label, width=320, height=40)
            entry.pack(pady=7)
            if default:
                entry.insert(0, default)
            fields[key] = entry

        def save():
            try:
                name = fields["name"].get()
                buying = int(fields["buying"].get().strip())
                selling = int(fields["selling"].get().strip())
                quantity = int(fields["quantity"].get().strip())
                if existing:
                    services.edit_product(existing["id"], name, buying, selling, quantity)
                else:
                    services.create_product(name, buying, selling, quantity)
                dialog.destroy()
                self.refresh_inventory()
                self.show_dashboard_refresh_if_needed()
                self.notify("Product saved successfully.")
            except (ValueError, TypeError) as exc:
                messagebox.showerror("Invalid product", str(exc), parent=dialog)
            except Exception as exc:
                if "UNIQUE constraint failed" in str(exc):
                    messagebox.showerror("Duplicate product", "A product with this name already exists.", parent=dialog)
                else:
                    messagebox.showerror("Database error", str(exc), parent=dialog)

        ctk.CTkButton(dialog, text="Save Product", width=320, height=42,
                      command=save).pack(pady=22)

    def add_product_dialog(self):
        self.product_dialog()

    def edit_selected_product(self):
        product_id = self.selected_product_id()
        if product_id is None:
            return
        product = db.get_product(product_id)
        if product:
            self.product_dialog(product)

    def delete_selected_product(self):
        product_id = self.selected_product_id()
        if product_id is None:
            return
        if not messagebox.askyesno("Confirm deletion",
                                   "Delete this product? This cannot be undone.",
                                   parent=self):
            return
        try:
            services.remove_product(product_id)
            self.refresh_inventory()
            self.notify("Product deleted.")
        except Exception as exc:
            self.show_error(exc)

    def show_dashboard_refresh_if_needed(self):
        # The dashboard will always show current values when next opened.
        pass

    def show_sales(self):
        self.clear_content()
        self.set_active("Sales")
        self.page_title("Sales", "Record sales and automatically deduct stock.")
        card = ctk.CTkFrame(self.content, fg_color=CARD, corner_radius=12)
        card.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(card, text="New Sale", font=("Arial", 20, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=20, pady=20)
        products = db.get_products()
        self.sale_choices = {f'{p["name"]} (available: {p["quantity"]})': p["id"] for p in products}
        if not products:
            ctk.CTkLabel(card, text="Add products to inventory before recording sales.",
                         text_color=ORANGE).pack(anchor="w", padx=20, pady=10)
            return
        self.sale_product_var = tk.StringVar(value=next(iter(self.sale_choices)))
        ctk.CTkOptionMenu(card, variable=self.sale_product_var,
                          values=list(self.sale_choices)).pack(fill="x", padx=20, pady=8)
        self.sale_quantity = ctk.CTkEntry(card, placeholder_text="Quantity to sell", height=40)
        self.sale_quantity.pack(fill="x", padx=20, pady=8)
        ctk.CTkButton(card, text="Process Sale", height=42,
                      command=self.process_sale).pack(anchor="e", padx=20, pady=20)
        history = ctk.CTkFrame(self.content, fg_color="transparent")
        history.pack(fill="both", expand=True)
        ctk.CTkLabel(history, text="Recent Sales", font=("Arial", 17, "bold"),
                     text_color=TEXT).pack(anchor="w", pady=(12, 3))
        tree = self.make_tree(history, ("id", "items", "total", "profit", "date"),
                              ("Sale ID", "Items", "Total", "Gross Profit", "Date"), 7)
        for sale in db.recent_sales(15):
            tree.insert("", "end", values=(sale["id"], sale["items"] or "",
                         money(sale["total_amount"]),
                         money(sale["total_amount"] - sale["total_cost"]),
                         sale["created_at"]))

    def process_sale(self):
        try:
            product_id = self.sale_choices[self.sale_product_var.get()]
            quantity = int(self.sale_quantity.get().strip())
            result = services.sell_product(product_id, quantity)
            self.notify(
                f'Sale #{result["sale_id"]} recorded.\n'
                f'Product: {result["product"]}\n'
                f'Quantity: {result["quantity"]}\n'
                f'Total: {money(result["total"])}\n'
                f'Gross profit: {money(result["profit"])}\n'
                f'Remaining stock: {result["remaining"]}'
            )
            self.show_sales()
        except Exception as exc:
            self.show_error(exc)

    def show_restock(self):
        self.clear_content()
        self.set_active("Restock")
        self.page_title("Restock", "Increase available product quantities.")
        card = ctk.CTkFrame(self.content, fg_color=CARD, corner_radius=12)
        card.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(card, text="Restock Product", font=("Arial", 20, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=20, pady=20)
        products = db.get_products()
        self.restock_choices = {f'{p["name"]} (current: {p["quantity"]})': p["id"] for p in products}
        if not products:
            ctk.CTkLabel(card, text="Add a product before restocking.",
                         text_color=ORANGE).pack(anchor="w", padx=20, pady=10)
            return
        self.restock_product_var = tk.StringVar(value=next(iter(self.restock_choices)))
        ctk.CTkOptionMenu(card, variable=self.restock_product_var,
                          values=list(self.restock_choices)).pack(fill="x", padx=20, pady=8)
        self.restock_quantity = ctk.CTkEntry(card, placeholder_text="Quantity to add", height=40)
        self.restock_quantity.pack(fill="x", padx=20, pady=8)
        ctk.CTkButton(card, text="Restock", height=42,
                      command=self.process_restock).pack(anchor="e", padx=20, pady=20)

    def process_restock(self):
        try:
            product_id = self.restock_choices[self.restock_product_var.get()]
            quantity = int(self.restock_quantity.get().strip())
            db.restock_product(product_id, quantity)
            self.notify("Stock replenished successfully.")
            self.show_restock()
        except Exception as exc:
            self.show_error(exc)

    def show_settings(self):
        self.clear_content()
        self.set_active("Settings")
        self.page_title("Settings", "Configure your StockPilot workspace.")
        card = ctk.CTkFrame(self.content, fg_color=CARD, corner_radius=12)
        card.pack(fill="x", padx=10, pady=10)
        ctk.CTkLabel(card, text="Appearance", font=("Arial", 17, "bold"),
                     text_color=TEXT).pack(anchor="w", padx=20, pady=15)
        appearance = ctk.CTkOptionMenu(
            card, values=["Dark", "Light", "System"],
            command=lambda value: ctk.set_appearance_mode(value.lower()))
        appearance.set("Dark")
        appearance.pack(anchor="w", padx=20, pady=10)
        ctk.CTkLabel(card, text=f"Database file: {db.DB_PATH}",
                     text_color=MUTED, wraplength=800).pack(anchor="w", padx=20, pady=15)


if __name__ == "__main__":
    app = StockPilot()
    app.mainloop()
