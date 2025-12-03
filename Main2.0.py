import tkinter as tk
from tkinter import ttk, messagebox
import time
import datetime
import os
import csv

class Main(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Shop Management App")
        self.geometry("300x400")
        self.configure(bg="black")

        date = datetime.date.today()
        self.daily_purchase_Filename = "Data\\Daily_Purchase\\"+str(date)+"_Purchase.csv"
        self.daily_sale_Filename = "Data\\Daily_Sell\\"+str(date)+"_Sell.csv"
        
        self.Stock_Filename = "Data\\Inventory\\stock.csv"
        self.daily_hissab_Filename = "Hissab_"+str(date)+".csv"

        self.current_frame = None
        self.show_home()
        self.stock = self.Stock_Filename

        
        
    def switch_frame(self, frame_class):
        #Destroy current frame and replace with new one
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = frame_class(self)
        self.current_frame.pack(fill="both", expand=True)

    def show_home(self):
        self.switch_frame(HomeFrame)

    def show_sell(self):
        self.switch_frame(SellFrame)

    def show_purchase(self):
        self.switch_frame(PurchaseFrame)

    def show_stock(self):
        self.switch_frame(StockFrame)

# Custom Autocomplete Combobox
class AutocompleteCombobox(ttk.Combobox):
    def set_completion_list(self, completion_list):
        self._completion_list = sorted(completion_list, key=str.lower)
        self['values'] = self._completion_list
        self.bind('<KeyRelease>', self._handle_keyrelease)

    def _handle_keyrelease(self, event):
        if event.keysym == "BackSpace":
            self.delete(self.index(tk.INSERT), tk.END)
        elif event.keysym == "Return":
            return

        value = self.get().lower()
        if value == '':
            data = self._completion_list
        else:
            data = [item for item in self._completion_list if value in item.lower()]
        
        self['values'] = data
        if data:
            self.event_generate('<Down>')

#Simple AutocompleteEntry
class SimpleAutocompleteEntry(ttk.Entry):
    def __init__(self, suggestion_list, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.suggestion_list = suggestion_list
        self.var = self["textvariable"] = tk.StringVar()
        self.var.trace("w", self.check_autocomplete)

    def check_autocomplete(self, *args):
        value = self.var.get()
        if value == "":
            return
        for item in self.suggestion_list:
            if item.lower().startswith(value.lower()):
                self.var.set(item)
                self.icursor(len(value))  # cursor stays after typed chars
                self.select_range(len(value), tk.END)
                break
class item_row():
    def __init__(self):
        self.row = []
        self.item = []
        with open("Data\\Inventory\\stock.csv", "r") as file:
            reader = csv.reader(file)
            for row in reader:
                self.row.append(row)
                if row[0] == "Product Name":
                    pass
                else:
                    self.item.append(row[0])
                    
class HomeFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="black")
        
        # Title
        title = tk.Label(self, text="GANESH\nRESTAURANT",fg="white", font=("Arial", 16, "bold"), bg="black")
        title.pack(pady=15, ipady=0)

        # Buttons
        btn_purchase = ttk.Button(self, text="Purchase", command=master.show_purchase)
        btn_purchase.pack(pady=15)#Purchase
        
        btn_sell = ttk.Button(self, text="Sell", command=master.show_sell)
        btn_sell.pack(pady=10)#Sell

        btn_stock = ttk.Button(self, text="Stock", command=master.show_stock)
        btn_stock.pack(pady=10)#Stock

class SellFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="black")

        tk.Label(self, text="Sell Commodity", font=("Arial", 16), fg="white",bg="black").pack(pady=10)

        #Product
        tk.Label(self, text="Product", anchor="w", bg="black", fg="white").pack(fill="x", padx=20)
        self.product = AutocompleteCombobox(self)
        self.product.set_completion_list(item_row().item)
        self.product.pack(fill="x", padx=20, pady=5)

        #Selling-Price
        tk.Label(self, text="Selling Price(Per KG/Piece)", anchor="w", bg="black", fg="white").pack(fill="x", padx=20)
        self.selling_price = ttk.Entry(self)
        self.selling_price.pack(fill="x", padx=20, pady=5)
        
        #Quantity
        tk.Label(self, text="Quantity(Per KG/Piece)", anchor="w", bg="black", fg="white").pack(fill="x", padx=20)
        self.qty = ttk.Entry(self)
        self.qty.pack(fill="x", padx=20, pady=5)
        
        # Add Button
        add_btn = ttk.Button(self, text="Done", command=self.done_btn)
        add_btn.pack(pady=10,padx=1,side=tk.RIGHT)

        # Back Button
        back_btn = ttk.Button(self, text="Back", command=master.show_home)
        back_btn.pack(pady=5,padx=1,side=tk.LEFT)

    def done_btn(self):
        commodity = self.product.get()
        selling_price = self.selling_price.get()
        qty = self.qty.get()
        dt = datetime.datetime.now()
        total = float(selling_price)*float(qty)

        messagebox.showinfo("Item Sold", f"{commodity} Sold.\nTotal: ₹{total:.2f}")
        if not os.path.exists(self.master.daily_sale_Filename):
            Excel_Manager().create_csv(filename=self.master.daily_sale_Filename, column_names="Product,Selling Price,Qty,Date&Time,Total")
            Excel_Manager().append_row(FILENAME=self.master.daily_sale_Filename, values=[commodity,selling_price,qty,dt,total])
            Excel_Manager().update_sell_qty(FILENAME=self.master.Stock_Filename, For=commodity, To=qty)
            self.product.set("")
            self.selling_price.delete(0, tk.END)
            self.qty.delete(0, tk.END)
        else:
            Excel_Manager().append_row(FILENAME=self.master.daily_sale_Filename, values=[commodity,selling_price,qty,dt,total])
            Excel_Manager().update_sell_qty(FILENAME=self.master.Stock_Filename, For=commodity, To=qty)
            self.product.set("")
            self.selling_price.delete(0, tk.END)
            self.qty.delete(0, tk.END)
            
class PurchaseFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="black")

        tk.Label(self, text="Purchase Commodity", font=("Arial", 16), bg="black", fg="white").pack(pady=10)

        # Commodity Name
        tk.Label(self, text="Product", anchor="w", bg="black", fg="white").pack(fill="x", padx=20)
        self.commodity_entry = SimpleAutocompleteEntry(item_row().item,self)
        self.commodity_entry.pack(fill="x", padx=20, pady=5)

        # Intake Price
        tk.Label(self, text="Intake Price (Per Piece/kg)", anchor="w", bg="black", fg="white").pack(fill="x", padx=20)
        self.intake_price_entry = ttk.Entry(self)
        self.intake_price_entry.pack(fill="x", padx=20, pady=5)

        # Selling Price
        tk.Label(self, text="Selling Price (Per Piece/kg)", anchor="w", bg="black", fg="white").pack(fill="x", padx=20)
        self.selling_price_entry = ttk.Entry(self)
        self.selling_price_entry.pack(fill="x", padx=20, pady=5)

        # Quantity
        tk.Label(self, text="Quantity", anchor="w", bg="black", fg="white").pack(fill="x", padx=20)
        self.qty_entry = ttk.Entry(self)
        self.qty_entry.pack(fill="x", padx=20, pady=5)
        
        # Add Button
        add_btn = ttk.Button(self, text="Done", command=self.add_btn)
        add_btn.pack(pady=10)

        # Back Button
        back_btn = ttk.Button(self, text="Back", command=master.show_home)
        back_btn.pack(pady=5)

    def add_btn(self):
        commodity = self.commodity_entry.get()
        intake_price = self.intake_price_entry.get()
        selling_price = self.selling_price_entry.get()
        qty = self.qty_entry.get()
        dt = datetime.datetime.now()
        total = float(intake_price)*float(qty)

        messagebox.showinfo("Item Purchased!", f"{commodity} Purchased.\nAt Rate:{intake_price}.\nTotal: ₹{total:.2f}")
        if not os.path.exists(self.master.daily_purchase_Filename):
            Excel_Manager().create_csv(filename=self.master.daily_purchase_Filename, column_names="Product,Intake Price,Qty,Date&Time,Total")
            Excel_Manager().append_row(FILENAME=self.master.daily_purchase_Filename, values=[commodity,intake_price,qty,dt,total])
            if not item_row().item == []:
                for i in item_row().item:
                    if i == commodity:
                        Excel_Manager().update_purchase_qty(FILENAME=self.master.Stock_Filename, For=commodity, To=qty)
                    else:
                        Excel_Manager().append_row(FILENAME=self.master.Stock_Filename, values=[commodity,qty,selling_price])
            else:
                Excel_Manager().append_row(FILENAME=self.master.Stock_Filename, values=[commodity,qty,selling_price])

            self.commodity_entry.delete(0, tk.END)
            self.qty_entry.delete(0, tk.END)
            self.intake_price_entry.delete(0, tk.END)
            self.selling_price_entry.delete(0, tk.END)
        else:
            Excel_Manager().append_row(FILENAME=self.master.daily_purchase_Filename, values=[commodity,intake_price,qty,dt,total])
            item_row()
            if not item_row().item == []:
                for i in item_row().item:
                    if i == commodity:
                        Excel_Manager().update_purchase_qty(FILENAME=self.master.Stock_Filename, For=commodity, To=qty)
                    else:
                        Excel_Manager().append_row(FILENAME=self.master.Stock_Filename, values=[commodity,qty,selling_price])
            else:
                Excel_Manager().append_row(FILENAME=self.master.Stock_Filename, values=[commodity,qty,selling_price])
                
            self.commodity_entry.delete(0, tk.END)
            self.qty_entry.delete(0, tk.END)
            self.intake_price_entry.delete(0, tk.END)
            self.selling_price_entry.delete(0, tk.END)

class StockFrame(tk.Frame):
    def __init__(self, master):
        super().__init__(master, bg="black")

        # Title
        tk.Label(self, text="Stock", font=("Arial", 16), bg="black", fg="white").pack(pady=5)

        # 🔎 Search bar frame
        search_frame = tk.Frame(self, bg="black")
        search_frame.pack(pady=5)

        tk.Label(search_frame, text="Search Product:", bg="black", fg="white").pack(side=tk.LEFT, padx=5)

        self.search_entry = ttk.Entry(search_frame, width=13)
        self.search_entry.pack(side=tk.LEFT, padx=5)

        search_btn = ttk.Button(search_frame, text="Search", command=self.search_product,width=5.5)
        search_btn.pack(side=tk.LEFT, padx=5)

        reset_btn = ttk.Button(search_frame, text="Reset", command=self.reset_table,width=5)
        reset_btn.pack(side=tk.LEFT, padx=5)

        # Table + Scrollbars
        frame = ttk.Frame(self)
        frame.pack(fill="both", expand=True)

        self.table = ttk.Treeview(frame)
        self.table.pack(side="left", fill="both", expand=True)

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")

        # Buttons
        btn_frame = tk.Frame(self, bg="black")
        btn_frame.pack(pady=10)

        sort_btn = ttk.Button(btn_frame, text="Sort", command=self.sort_btn)
        sort_btn.pack(side=tk.RIGHT, padx=10)

        back_btn = ttk.Button(btn_frame, text="Back", command=master.show_home)
        back_btn.pack(side=tk.LEFT, padx=10)

        load_btn = ttk.Button(btn_frame, text="Load CSV", command=self.load_csv)
        load_btn.pack(side=tk.LEFT, padx=10)

        self.current_file = None   # Store last loaded file

    def load_csv(self):
        """Open file dialog and load CSV"""
        file_path = self.master.Stock_Filename
        if not file_path:
            return

        self.current_file = file_path
        self.show_csv(file_path)

    def show_csv(self, file_path):
        """Display all CSV data in table"""
        for row in self.table.get_children():
            self.table.delete(row)

        with open(file_path, newline="") as file:
            reader = csv.reader(file)
            headers = next(reader)

            # Setup columns
            self.table["columns"] = headers
            self.table["show"] = "headings"

            for col in headers:
                self.table.heading(col, text=col)
                self.table.column(col, width=120, anchor="center")

            # Insert rows
            for row in reader:
                self.table.insert("", tk.END, values=row)

    def search_product(self):
        """Search only in Product Name column"""
        query = self.search_entry.get().strip().lower()
        if not query or not self.current_file:
            return

        with open(self.current_file, newline="") as file:
            reader = csv.reader(file)
            headers = next(reader)

            # Ensure Product Name column exists
            if "Product Name" not in headers:
                print("No 'Product Name' column found in CSV")
                return

            name_index = headers.index("Product Name")

            # Clear table
            for row in self.table.get_children():
                self.table.delete(row)

            self.table["columns"] = headers
            self.table["show"] = "headings"

            for col in headers:
                self.table.heading(col, text=col)
                self.table.column(col, width=120, anchor="center")

            found = False
            for row in reader:
                if query in str(row[name_index]).lower():
                    self.table.insert("", tk.END, values=row)
                    found = True

            if not found:
                self.table.insert("", tk.END, values=["No matching product found"] + [""]*(len(headers)-1))

    def reset_table(self):
        """Reload full CSV after search"""
        if self.current_file:
            self.show_csv(self.current_file)

    def sort_btn(self):
        """Placeholder for sorting feature"""
        Excel_Manager().sort_csv(FILENAME=self.master.Stock_Filename, column_name="Product Name", sort_order="asc")
        
class Excel_Manager():
    date = datetime.date.today()
    daily_purchase_Filename = "/Data/Daily_Purchase-Sell"+str(date)+"_Purchase.csv"
    daily_sale_Filename = "/Data/Daily_Purchase-Sell"+str(date)+"_Sale.csv"
    Stock_Filename = "Data/Inventory/stock.csv"
    daily_hissab_Filename = "Hissab_"+str(date)+".csv"

    def create_csv(self, filename, column_names):
        headers = column_names.split(",")
        with open(filename, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([h.strip() for h in headers])
        print("New CSV file created with headers:", headers)

    def read_csv(self, FILENAME):
        if not os.path.exists(FILENAME):
            print("No CSV file found. Create one first.")
            return
        with open(FILENAME, "r") as file:
            reader = csv.reader(file)
            for row in reader:
                print(row)

    def append_row(self, FILENAME, values):
        if not os.path.exists(FILENAME):
            print("No CSV file found. Create one first.")
            return
        with open(FILENAME, "r") as file:
            reader = csv.reader(file)
            headers = next(reader)
            
        with open(FILENAME, "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(values)
        print("Row added successfully!")

    def update_sell_qty(self, FILENAME, For, To):
        if not os.path.exists(FILENAME):
            print("No CSV file found. Create one first.")
            return
        rows = []
        with open(FILENAME, "r") as file:
            reader = csv.reader(file)
            rows = list(reader)

        name_to_update = For
        found = False
        for row in rows:
            if row[0] == name_to_update:
                print("Current row:", row)
                new_val = float(To)
                if new_val:
                    row[1] = float(row[1])-new_val
            found = True
        if found:
            with open(FILENAME, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerows(rows)
            print("Row updated successfully!")
        else:
            print("Row not found.")

    def update_purchase_qty(self, FILENAME, For, To):
        if not os.path.exists(FILENAME):
            print("No CSV file found. Create one first.")
            return
        rows = []
        with open(FILENAME, "r") as file:
            reader = csv.reader(file)
            rows = list(reader)

        name_to_update = For
        found = False
        for row in rows:
            if row[0] == name_to_update:
                print("Current row:", row)
                new_val = float(To)
                if new_val:
                    row[1] = float(row[1])+new_val
            found = True
        if found:
            with open(FILENAME, "w", newline="") as file:
                writer = csv.writer(file)
                writer.writerows(rows)
            print("Row updated successfully!")
        else:
            print("Row not found.")

    def search_csv(self, FILENAME, column, value):
        if not os.path.exists(FILENAME):
            print("No CSV file found. Create one first.")
            return
        with open(FILENAME, "r") as file:
            reader = csv.reader(file)
            header = next(reader)
            col_name = column
            value = value
            if col_name not in header:
                print("Column not found.")
                return
            col_index = header.index(col_name)
            results = [row for row in reader if row[col_index] == value]

        if results:
            print("Search results:")
            for r in results:
                print(r)
        else:
            print("No matches found.")

    def sort_csv(self, FILENAME, column_name, sort_order):
        if not os.path.exists(FILENAME):
            print("No CSV file found. Create one first.")
            return
        with open(FILENAME, "r") as file:
            reader = csv.reader(file)
            header = next(reader)
            rows = list(reader)

        col_name = column_name
        if col_name not in header:
            print("Column not found.")
            return
        col_index = header.index(col_name)
        order = sort_order.strip().lower()
        reverse = order == "desc"

        try:
            rows.sort(key=lambda x: int(x[col_index]), reverse=reverse)
        except ValueError:
            rows.sort(key=lambda x: x[col_index], reverse=reverse)

        with open(FILENAME, "w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(header)
            writer.writerows(rows)

        print(f"CSV sorted by {col_name} in {order} order.")

if __name__ == "__main__":
    app = Main()
    app.mainloop()

