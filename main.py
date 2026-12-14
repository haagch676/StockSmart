import tkinter as tk
from tkinter import ttk, messagebox, filedialog, simpledialog
from decimal import Decimal, InvalidOperation
import sqlite3

from database import (
    initialize_database,
    get_connection,
    get_products,
    get_transactions
)

from inventory import (
    get_status,
    get_dashboard,
    get_restock_quantity,
    get_restock_cost,
    get_inventory_value,
    filter_products,
    update_stock,
    create_budget_plan,
    export_restock_report
)


class StockSmart:

    def __init__(self, root):
        self.root = root
        self.root.title("StockSmart | Inventory Management")
        self.root.geometry("1250x800")
        self.root.minsize(1000, 650)
        self.root.configure(bg="#f1f5f9")

        try:
            self.root.state("zoomed")
        except tk.TclError:
            pass

        self.current_filter = "All"
        self.search = tk.StringVar()
        self.cards = {}

        self.sort_field = None
        self.sort_reverse = False

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            rowheight=30,
            font=("Segoe UI", 10),
            background="white",
            fieldbackground="white"
        )

        style.configure(
            "Treeview.Heading",
            font=("Segoe UI", 10, "bold"),
            background="#e2e8f0"
        )

        style.configure(
            "TButton",
            font=("Segoe UI", 10),
            padding=6
        )

        self.build_interface()
        self.refresh()

    # BUILD MAIN INTERFACE

    def build_interface(self):

        header = tk.Frame(self.root, bg="#0f172a", pady=12)
        header.pack(fill="x")

        tk.Label(
            header,
            text="StockSmart",
            font=("Segoe UI", 26, "bold"),
            bg="#0f172a",
            fg="white"
        ).pack(anchor="w", padx=25)

        tk.Label(
            header,
            text="Small Business Inventory Management",
            font=("Segoe UI", 11),
            bg="#0f172a",
            fg="#94a3b8"
        ).pack(anchor="w", padx=27)

        # DASHBOARD CARDS

        dashboard = tk.Frame(self.root, bg="#f1f5f9")
        dashboard.pack(fill="x", padx=20, pady=10)

        card_info = [
            ("total_products", "Total Products", "All", "#2563eb"),
            ("healthy_stock", "Healthy Stock", "Healthy", "#15803d"),
            ("low_stock", "Low Stock", "Low Stock", "#d97706"),
            ("out_of_stock", "Out of Stock", "Out of Stock", "#dc2626")
        ]

        for key, title, status, color in card_info:

            card = tk.Frame(
                dashboard,
                bg="white",
                highlightbackground=color,
                highlightthickness=2,
                cursor="hand2"
            )

            card.pack(
                side="left",
                expand=True,
                fill="both",
                padx=5
            )

            label = tk.Label(
                card,
                text=title,
                bg="white",
                fg="#475569",
                font=("Segoe UI", 11)
            )

            label.pack(pady=(8, 0))

            value = tk.Label(
                card,
                text="0",
                bg="white",
                fg=color,
                font=("Segoe UI", 24, "bold")
            )

            value.pack()

            hint = tk.Label(
                card,
                text="Click to view products",
                bg="white",
                fg="#64748b",
                font=("Segoe UI", 9)
            )

            hint.pack(pady=(0, 8))

            self.cards[key] = value

            for widget in (card, label, value, hint):
                widget.bind(
                    "<Button-1>",
                    lambda event, s=status: self.set_filter(s)
                )

        # FINANCIAL SUMMARY

        finances = tk.Frame(self.root, bg="#f1f5f9")
        finances.pack(fill="x", padx=25, pady=(0, 8))

        self.value_label = tk.Label(
            finances,
            font=("Segoe UI", 15, "bold"),
            bg="white",
            fg="#0f172a",
            padx=20,
            pady=10
        )

        self.value_label.pack(
            side="left",
            expand=True,
            fill="x",
            padx=4
        )

        self.restock_label = tk.Label(
            finances,
            font=("Segoe UI", 15, "bold"),
            bg="white",
            fg="#d97706",
            padx=20,
            pady=10,
            cursor="hand2"
        )

        self.restock_label.pack(
            side="left",
            expand=True,
            fill="x",
            padx=4
        )

        self.restock_label.bind(
            "<Button-1>",
            lambda event: self.set_filter("Needs Restock")
        )

        # FOOTER

        self.footer = tk.Label(
            self.root,
            text="",
            bg="#0f172a",
            fg="white",
            anchor="w",
            padx=25,
            pady=6
        )

        self.footer.pack(fill="x", side="bottom")

        # REPORT BUTTONS

        reports = tk.Frame(self.root, bg="#f1f5f9")

        reports.pack(
            side="bottom",
            fill="x",
            padx=25,
            pady=(5, 8)
        )

        report_buttons = [
            ("Restock Budget Planner", self.budget_planner),
            ("Transaction History", self.transaction_history),
            ("Export Restock Report", self.export_report),
            ("Refresh Dashboard", self.refresh)
        ]

        for title, command in report_buttons:

            ttk.Button(
                reports,
                text=title,
                command=command
            ).pack(
                side="left",
                expand=True,
                fill="x",
                padx=3
            )

        # PRODUCT MANAGEMENT BUTTONS

        actions = tk.Frame(self.root, bg="#f1f5f9")

        actions.pack(
            side="bottom",
            fill="x",
            padx=25,
            pady=5
        )

        buttons = [
            ("Add Product", self.add_product),
            ("Edit Product", self.edit_product),
            ("Delete Product", self.delete_product),
            ("Product Details", self.product_details),
            ("Receive Stock", lambda: self.change_stock(True)),
            ("Sell Stock", lambda: self.change_stock(False))
        ]

        for title, command in buttons:

            ttk.Button(
                actions,
                text=title,
                command=command
            ).pack(
                side="left",
                expand=True,
                fill="x",
                padx=3
            )

        # SEARCH AND FILTER

        toolbar = tk.Frame(self.root, bg="#f1f5f9")
        toolbar.pack(fill="x", padx=25, pady=5)

        self.heading = tk.Label(
            toolbar,
            text="All Products",
            font=("Segoe UI", 16, "bold"),
            bg="#f1f5f9",
            fg="#0f172a"
        )

        self.heading.pack(side="left")

        ttk.Button(
            toolbar,
            text="Clear Filters",
            command=self.clear_filters
        ).pack(side="right", padx=5)

        ttk.Entry(
            toolbar,
            textvariable=self.search,
            width=25
        ).pack(side="right", padx=5)

        tk.Label(
            toolbar,
            text="Search:",
            bg="#f1f5f9"
        ).pack(side="right")

        # INVENTORY TABLE

        table_frame = tk.Frame(self.root)

        table_frame.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=8
        )

        columns = (
            "id",
            "name",
            "category",
            "quantity",
            "status",
            "cost",
            "reorder",
            "restock"
        )

        self.table = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=6
        )

        headings = [
            ("id", "Product ID", 85),
            ("name", "Product Name", 170),
            ("category", "Category", 110),
            ("quantity", "In Stock", 75),
            ("status", "Status", 115),
            ("cost", "Unit Cost", 85),
            ("reorder", "Recommended Buy", 130),
            ("restock", "Restock Cost", 100)
        ]

        self.column_titles = {}

        for column, title, width in headings:

            self.column_titles[column] = title

            self.table.heading(
                column,
                text=title,
                command=lambda c=column: self.sort_column(c)
            )

            self.table.column(
                column,
                width=width,
                anchor="center"
            )

        # COLOR-CODED INVENTORY STATUS

        self.table.tag_configure(
            "Healthy",
            background="#f0fdf4",
            foreground="#166534"
        )

        self.table.tag_configure(
            "Low Stock",
            background="#fffbeb",
            foreground="#92400e"
        )

        self.table.tag_configure(
            "Out of Stock",
            background="#fef2f2",
            foreground="#991b1b"
        )

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.table.yview
        )

        self.table.configure(
            yscrollcommand=scrollbar.set
        )

        scrollbar.pack(side="right", fill="y")

        self.table.pack(
            fill="both",
            expand=True
        )

        self.table.bind(
            "<Double-1>",
            self.handle_double_click
        )

        self.search.trace_add(
            "write",
            lambda *args: self.refresh_table()
        )

    # DOUBLE-CLICK PRODUCT DETAILS

    def handle_double_click(self, event):

        region = self.table.identify_region(
            event.x,
            event.y
        )

        if region == "cell":
            self.product_details()

    # SORT INVENTORY BY COLUMN

    def sort_column(self, column):

        if self.sort_field == column:
            self.sort_reverse = not self.sort_reverse

        else:
            self.sort_field = column
            self.sort_reverse = False

        self.apply_sort()

    def apply_sort(self):

        if self.sort_field is None:
            return

        column = self.sort_field

        numeric_columns = (
            "quantity",
            "cost",
            "reorder",
            "restock"
        )

        def sort_key(item):

            value = self.table.set(item, column)

            if column in numeric_columns:

                return float(
                    value.replace("$", "").replace(",", "")
                )

            if column == "id":

                if value.isdigit():
                    return (0, int(value))

                return (1, value.lower())

            if column == "status":

                order = {
                    "Out of Stock": 0,
                    "Low Stock": 1,
                    "Healthy": 2
                }

                return order.get(value, 3)

            return value.lower()

        items = list(self.table.get_children())

        items.sort(
            key=sort_key,
            reverse=self.sort_reverse
        )

        for index, item in enumerate(items):

            self.table.move(item, "", index)

        # Update sorting arrows

        for col, title in self.column_titles.items():

            if col == column:

                arrow = " ▼" if self.sort_reverse else " ▲"

                self.table.heading(
                    col,
                    text=title + arrow
                )

            else:

                self.table.heading(
                    col,
                    text=title
                )

    # REFRESH DASHBOARD

    def refresh(self):

        stats = get_dashboard()

        for key, label in self.cards.items():

            label.config(text=str(stats[key]))

        self.value_label.config(
            text=f"Inventory Value: ${stats['inventory_value']:,.2f}"
        )

        self.restock_label.config(
            text=f"Estimated Restock Cost: ${stats['restock_cost']:,.2f}"
        )

        self.refresh_table()

    def refresh_table(self):

        for item in self.table.get_children():

            self.table.delete(item)

        status = self.current_filter
        search = self.search.get()

        if status == "Needs Restock":

            products = [
                p for p in filter_products("All", search)
                if get_status(p) != "Healthy"
            ]

        else:

            products = filter_products(status, search)

        for product in products:

            status = get_status(product)

            self.table.insert(
                "",
                "end",
                iid=product["product_id"],
                values=(
                    product["product_id"],
                    product["name"],
                    product["category"],
                    product["quantity"],
                    status,
                    f"${product['unit_cost']:.2f}",
                    get_restock_quantity(product),
                    f"${get_restock_cost(product):.2f}"
                ),
                tags=(status,)
            )

        self.apply_sort()

        self.footer.config(
            text=f"Showing {len(products)} products | "
                 "Double-click a product for details | "
                 "Click column headings to sort"
        )

    def set_filter(self, status):

        self.current_filter = status

        title = "All Products" if status == "All" else status

        self.heading.config(text=title)

        self.refresh_table()

    def clear_filters(self):

        self.search.set("")
        self.set_filter("All")

    # SELECT PRODUCT

    def selected_product(self):

        selection = self.table.selection()

        if not selection:

            messagebox.showwarning(
                "Select Product",
                "Please select a product first."
            )

            return None

        product_id = selection[0]

        for product in get_products():

            if product["product_id"] == product_id:

                return product

        messagebox.showerror(
            "Error",
            "Product not found."
        )

        return None

    # PRODUCT DETAILS

    def product_details(self):

        product = self.selected_product()

        if product is None:
            return

        details = (
            f"Product ID: {product['product_id']}\n\n"
            f"Category: {product['category']}\n"
            f"Status: {get_status(product)}\n\n"
            f"Current quantity: {product['quantity']}\n"
            f"Low-stock threshold: "
            f"{product['low_stock_threshold']}\n"
            f"Desired stock level: {product['target_stock']}\n\n"
            f"Unit cost: ${product['unit_cost']:.2f}\n"
            f"Inventory value: "
            f"${get_inventory_value(product):.2f}\n\n"
            f"Recommended purchase: "
            f"{get_restock_quantity(product)} units\n"
            f"Estimated restock cost: "
            f"${get_restock_cost(product):.2f}"
        )

        messagebox.showinfo(
            product["name"],
            details
        )

    # ADD AND EDIT PRODUCTS

    def add_product(self):

        self.product_form()

    def edit_product(self):

        product = self.selected_product()

        if product is not None:

            self.product_form(product)

    def product_form(self, product=None):

        window = tk.Toplevel(self.root)

        window.title(
            "Edit Product" if product else "Add Product"
        )

        window.geometry("460x460")
        window.resizable(False, False)
        window.transient(self.root)
        window.grab_set()

        fields = [
            ("product_id", "Product ID"),
            ("name", "Product Name"),
            ("category", "Category"),
            ("quantity", "Current Quantity"),
            ("unit_cost", "Unit Cost ($)"),
            ("low_stock_threshold", "Low-Stock Threshold"),
            ("target_stock", "Desired Stock Level")
        ]

        entries = {}

        for index, (key, label) in enumerate(fields):

            tk.Label(
                window,
                text=label,
                font=("Segoe UI", 10)
            ).grid(
                row=index,
                column=0,
                padx=15,
                pady=10,
                sticky="w"
            )

            entry = ttk.Entry(window, width=24)

            entry.grid(
                row=index,
                column=1,
                padx=10,
                pady=10
            )

            if product is not None:

                entry.insert(0, str(product[key]))

                if key in ("product_id", "quantity"):

                    entry.config(state="readonly")

            entries[key] = entry

        def save_product():

            try:

                product_id = entries["product_id"].get().strip()
                name = entries["name"].get().strip()
                category = entries["category"].get().strip()

                if not all(
                    entry.get().strip()
                    for entry in entries.values()
                ):

                    raise ValueError("All fields are required.")

                quantity = int(entries["quantity"].get())

                cost = Decimal(
                    entries["unit_cost"].get()
                )

                threshold = int(
                    entries["low_stock_threshold"].get()
                )

                target = int(
                    entries["target_stock"].get()
                )

                if not cost.is_finite() or cost < 0:

                    raise ValueError(
                        "Unit cost must be nonnegative."
                    )

                if cost != cost.quantize(Decimal("0.01")):

                    raise ValueError(
                        "Unit cost must have no more "
                        "than two decimal places."
                    )

                if quantity < 0 or threshold < 0:

                    raise ValueError(
                        "Quantity and threshold cannot be negative."
                    )

                if target <= threshold:

                    raise ValueError(
                        "Desired stock must exceed "
                        "the low-stock threshold."
                    )

                with get_connection() as conn:

                    if product is None:

                        conn.execute("""
                            INSERT INTO products
                            VALUES (?, ?, ?, ?, ?, ?, ?)
                        """, (
                            product_id,
                            name,
                            category,
                            quantity,
                            float(cost),
                            threshold,
                            target
                        ))

                    else:

                        conn.execute("""
                            UPDATE products
                            SET name = ?,
                                category = ?,
                                unit_cost = ?,
                                low_stock_threshold = ?,
                                target_stock = ?
                            WHERE product_id = ?
                        """, (
                            name,
                            category,
                            float(cost),
                            threshold,
                            target,
                            product_id
                        ))

                window.destroy()

                self.clear_filters()
                self.refresh()

                if self.table.exists(product_id):

                    self.table.selection_set(product_id)
                    self.table.focus(product_id)
                    self.table.see(product_id)

                messagebox.showinfo(
                    "Success",
                    "Product saved successfully."
                )

            except sqlite3.IntegrityError:

                messagebox.showerror(
                    "Invalid Product",
                    "Product ID already exists or data is invalid.",
                    parent=window
                )

            except (ValueError, InvalidOperation, OverflowError) as error:

                messagebox.showerror(
                    "Invalid Input",
                    str(error),
                    parent=window
                )

        ttk.Button(
            window,
            text="Save Product",
            command=save_product
        ).grid(
            row=8,
            column=0,
            pady=15
        )

        ttk.Button(
            window,
            text="Cancel",
            command=window.destroy
        ).grid(
            row=8,
            column=1,
            pady=15
        )

    # DELETE PRODUCTS

    def delete_product(self):

        product = self.selected_product()

        if product is None:
            return

        confirmed = messagebox.askyesno(
            "Delete Product",
            f"Are you sure you want to delete "
            f"{product['name']}?\n\n"
            "This action cannot be undone."
        )

        if confirmed:

            with get_connection() as conn:

                conn.execute(
                    "DELETE FROM products WHERE product_id = ?",
                    (product["product_id"],)
                )

            self.refresh()

    # RECEIVE OR SELL STOCK

    def change_stock(self, receive):

        product = self.selected_product()

        if product is None:
            return

        action = "Receive" if receive else "Sell"

        amount = simpledialog.askinteger(
            f"{action} Stock",
            f"{product['name']}\n"
            f"Current stock: {product['quantity']}\n\n"
            f"How many units would you like to "
            f"{action.lower()}?",
            minvalue=1,
            parent=self.root
        )

        if amount is None:
            return

        try:

            new_quantity = update_stock(
                product["product_id"],
                amount if receive else -amount
            )

            self.refresh()

            messagebox.showinfo(
                "Inventory Updated",
                f"{product['name']}\n"
                f"New quantity: {new_quantity}"
            )

        except ValueError as error:

            messagebox.showerror(
                "Inventory Error",
                str(error)
            )

    # BUDGET PLANNER

    def budget_planner(self):

        budget = simpledialog.askstring(
            "Restocking Budget",
            "Enter your available restocking budget ($):",
            parent=self.root
        )

        if budget is None:
            return

        try:

            result = create_budget_plan(budget)

        except (ValueError, InvalidOperation) as error:

            messagebox.showerror(
                "Invalid Budget",
                str(error)
            )

            return

        window = tk.Toplevel(self.root)

        window.title("Restocking Budget Planner")
        window.geometry("850x480")

        tk.Label(
            window,
            text="Recommended Restocking Plan",
            font=("Segoe UI", 18, "bold")
        ).pack(pady=15)

        tk.Label(
            window,
            text="Out-of-stock products are prioritized first."
        ).pack()

        table = ttk.Treeview(
            window,
            columns=(
                "name",
                "status",
                "needed",
                "buy",
                "cost"
            ),
            show="headings",
            height=8
        )

        for column, title, width in [
            ("name", "Product", 180),
            ("status", "Status", 120),
            ("needed", "Units Needed", 100),
            ("buy", "Units to Buy", 100),
            ("cost", "Cost", 100)
        ]:

            table.heading(column, text=title)

            table.column(
                column,
                width=width,
                anchor="center"
            )

        for item in result["plan"]:

            table.insert(
                "",
                "end",
                values=(
                    item["name"],
                    item["status"],
                    item["needed"],
                    item["purchase_quantity"],
                    f"${item['cost']:.2f}"
                )
            )

        table.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=15
        )

        if not result["plan"]:

            tk.Label(
                window,
                text="No restocking purchases are recommended "
                     "within this budget.",
                fg="#92400e"
            ).pack()

        tk.Label(
            window,
            text=(
                f"Budget: ${result['budget']:.2f}  |  "
                f"Planned spending: ${result['total_cost']:.2f}  |  "
                f"Remaining: ${result['remaining_budget']:.2f}"
            ),
            font=("Segoe UI", 12, "bold")
        ).pack(pady=5)

        tk.Label(
            window,
            text="Planning only. Stock changes when "
                 "inventory is received."
        ).pack(pady=5)

        ttk.Button(
            window,
            text="Close",
            command=window.destroy
        ).pack(pady=10)

    # TRANSACTION HISTORY

    def transaction_history(self):

        window = tk.Toplevel(self.root)

        window.title("Inventory Transaction History")
        window.geometry("950x450")

        tk.Label(
            window,
            text="Transaction History",
            font=("Segoe UI", 18, "bold")
        ).pack(pady=15)

        table = ttk.Treeview(
            window,
            columns=(
                "date",
                "product",
                "type",
                "change",
                "previous",
                "new"
            ),
            show="headings",
            height=8
        )

        for column, title, width in [
            ("date", "Date and Time (UTC)", 180),
            ("product", "Product", 150),
            ("type", "Action", 100),
            ("change", "Change", 80),
            ("previous", "Previous Stock", 100),
            ("new", "New Stock", 100)
        ]:

            table.heading(column, text=title)

            table.column(
                column,
                width=width,
                anchor="center"
            )

        transactions = get_transactions()

        for transaction in transactions:

            table.insert(
                "",
                "end",
                values=(
                    transaction["timestamp"],
                    transaction["product_name"],
                    transaction["transaction_type"],
                    transaction["quantity_change"],
                    transaction["previous_quantity"],
                    transaction["new_quantity"]
                )
            )

        table.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        tk.Label(
            window,
            text=f"Total transactions: {len(transactions)}"
        ).pack(pady=5)

        ttk.Button(
            window,
            text="Close",
            command=window.destroy
        ).pack(pady=10)

    # EXPORT RESTOCK REPORT

    def export_report(self):

        filename = filedialog.asksaveasfilename(
            defaultextension=".csv",
            initialfile="restock_report.csv",
            filetypes=[("CSV Files", "*.csv")]
        )

        if filename:

            try:

                export_restock_report(filename)

                messagebox.showinfo(
                    "Export Successful",
                    f"Restocking report saved to:\n{filename}"
                )

            except OSError as error:

                messagebox.showerror(
                    "Export Error",
                    str(error)
                )


# START APPLICATION

if __name__ == "__main__":

    initialize_database()

    root = tk.Tk()
    app = StockSmart(root)
    root.mainloop()
