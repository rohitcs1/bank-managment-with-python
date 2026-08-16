import tkinter as tk
from tkinter import messagebox, ttk

from bank_system import BankSystem


class BankApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Bank Management System")
        self.root.geometry("1120x730")
        self.root.minsize(980, 640)

        self.palette = {
            "bg_top": "#fff7dc",
            "bg_bottom": "#f7d5b9",
            "shell": "#fffdf8",
            "card": "#fff4e1",
            "accent": "#ff6f3c",
            "accent_soft": "#ffd3bf",
            "text_main": "#3c2f2f",
            "text_muted": "#6f5b4b",
            "ok": "#2a9d8f",
            "table_head": "#f4b183",
        }

        self._animation_running = True
        self._blob_items = []
        self._title_phase = 0

        try:
            self.bank = BankSystem()
            self.bank.test_connection()
        except Exception as error:
            messagebox.showerror("Database Error", str(error))
            self.root.destroy()
            return

        self._setup_styles()
        self._build_ui()
        self._animate_background()
        self._pulse_title()
        self.root.protocol("WM_DELETE_WINDOW", self._close_app)

    def _close_app(self) -> None:
        self._animation_running = False
        self.root.destroy()

    def _setup_styles(self) -> None:
        style = ttk.Style(self.root)
        style.theme_use("clam")

        style.configure("Shell.TFrame", background=self.palette["shell"])
        style.configure("TFrame", background=self.palette["shell"])
        style.configure(
            "Card.TFrame",
            background=self.palette["card"],
            borderwidth=1,
            relief="solid",
        )
        style.configure(
            "Card.TLabelframe",
            background=self.palette["card"],
            bordercolor=self.palette["accent_soft"],
            borderwidth=2,
            relief="solid",
            padding=12,
        )
        style.configure(
            "Card.TLabelframe.Label",
            background=self.palette["card"],
            foreground=self.palette["text_main"],
            font=("Poppins", 11, "bold"),
        )

        style.configure(
            "TLabel",
            background=self.palette["shell"],
            foreground=self.palette["text_main"],
            font=("Poppins", 10),
        )
        style.configure(
            "Sub.TLabel",
            background=self.palette["shell"],
            foreground=self.palette["text_muted"],
            font=("Poppins", 10),
        )

        style.configure(
            "TEntry",
            fieldbackground="#fffdf8",
            foreground=self.palette["text_main"],
            bordercolor=self.palette["accent_soft"],
            lightcolor=self.palette["accent_soft"],
            darkcolor=self.palette["accent_soft"],
            padding=8,
            insertcolor=self.palette["text_main"],
        )

        style.configure(
            "Accent.TButton",
            background=self.palette["accent"],
            foreground="#ffffff",
            borderwidth=0,
            focusthickness=3,
            focuscolor=self.palette["accent_soft"],
            font=("Poppins", 10, "bold"),
            padding=(12, 8),
        )
        style.map(
            "Accent.TButton",
            background=[("active", "#e85c2d"), ("pressed", "#d75229")],
        )

        style.configure(
            "Secondary.TButton",
            background="#ffdbaa",
            foreground=self.palette["text_main"],
            borderwidth=0,
            font=("Poppins", 10, "bold"),
            padding=(10, 7),
        )
        style.map(
            "Secondary.TButton",
            background=[("active", "#ffc583"), ("pressed", "#ffb566")],
        )

        style.configure("TNotebook", background=self.palette["shell"], borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            font=("Poppins", 10, "bold"),
            padding=(12, 8),
            background="#ffe8cb",
            foreground=self.palette["text_main"],
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", self.palette["accent"]), ("active", "#ff9b72")],
            foreground=[("selected", "#ffffff")],
        )

        style.configure(
            "Treeview",
            background="#fffaf0",
            fieldbackground="#fffaf0",
            foreground=self.palette["text_main"],
            rowheight=30,
            bordercolor=self.palette["accent_soft"],
            font=("Poppins", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=self.palette["table_head"],
            foreground=self.palette["text_main"],
            borderwidth=0,
            font=("Poppins", 10, "bold"),
            padding=8,
        )
        style.map("Treeview.Heading", background=[("active", "#eea26d")])

    def _build_ui(self) -> None:
        self.bg_canvas = tk.Canvas(self.root, highlightthickness=0)
        self.bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.root.bind("<Configure>", self._on_resize)

        self.shell = ttk.Frame(self.root, style="Shell.TFrame", padding=18)
        self.shell.place(relx=0.5, rely=0.5, anchor="center", relwidth=0.95, relheight=0.93)

        header = ttk.Frame(self.shell)
        header.pack(fill="x", pady=(4, 12))

        self.title_label = tk.Label(
            header,
            text="BLOSSOM BANK",
            bg=self.palette["shell"],
            fg=self.palette["accent"],
            font=("Montserrat", 24, "bold"),
        )
        self.title_label.pack(anchor="w")

        ttk.Label(
            header,
            text="Fast banking workflow with a vivid dashboard experience",
            style="Sub.TLabel",
        ).pack(anchor="w", pady=(2, 0))

        # status (create early so tab initialization can update it)
        self.status_var = tk.StringVar(value="Connected to MySQL and ready")
        self.status_label = tk.Label(
            self.shell,
            textvariable=self.status_var,
            bg=self.palette["accent_soft"],
            fg=self.palette["text_main"],
            padx=12,
            pady=8,
            font=("Poppins", 10, "bold"),
            anchor="w",
        )
        self.status_label.pack(fill="x", pady=(10, 0))

        self.notebook = ttk.Notebook(self.shell)
        self.notebook.pack(fill="both", expand=True)

        self._create_tab_create_account()
        self._create_tab_deposit()
        self._create_tab_withdraw()
        self._create_tab_transfer()
        self._create_tab_account_details()
        self._create_tab_history()
        self._create_tab_all_accounts()

        

    def _set_status(self, message: str, success: bool = True) -> None:
        self.status_var.set(message)
        self.status_label.configure(bg="#c9f7df" if success else "#ffd2cc")

    def _create_card(self, parent: ttk.Frame, title: str) -> ttk.LabelFrame:
        card = ttk.LabelFrame(parent, text=title, style="Card.TLabelframe")
        card.pack(fill="both", expand=True, padx=12, pady=12)
        return card

    def _on_resize(self, _event=None) -> None:
        self._draw_gradient_background()

    def _draw_gradient_background(self) -> None:
        canvas = self.bg_canvas
        canvas.delete("gradient")
        width = max(canvas.winfo_width(), 2)
        height = max(canvas.winfo_height(), 2)

        r1, g1, b1 = self.root.winfo_rgb(self.palette["bg_top"])
        r2, g2, b2 = self.root.winfo_rgb(self.palette["bg_bottom"])

        for i in range(height):
            ratio = i / height
            nr = int(r1 + (r2 - r1) * ratio) // 256
            ng = int(g1 + (g2 - g1) * ratio) // 256
            nb = int(b1 + (b2 - b1) * ratio) // 256
            color = f"#{nr:02x}{ng:02x}{nb:02x}"
            canvas.create_line(0, i, width, i, tags="gradient", fill=color)

        if not self._blob_items:
            self._create_blobs(width, height)
        else:
            canvas.tag_raise("blob")

    def _create_blobs(self, width: int, height: int) -> None:
        blob_specs = [
            (60, 80, 260, 280, "#ffaf8f", 1.1, 0.9),
            (width - 300, 40, width - 80, 260, "#f7c76e", -1.0, 0.8),
            (120, height - 270, 360, height - 30, "#9fd8cf", 0.8, -1.2),
            (width - 360, height - 290, width - 120, height - 50, "#ffd3bf", -0.9, -0.8),
        ]
        for x1, y1, x2, y2, color, dx, dy in blob_specs:
            item = self.bg_canvas.create_oval(
                x1,
                y1,
                x2,
                y2,
                fill=color,
                outline="",
                stipple="gray50",
                tags="blob",
            )
            self._blob_items.append({"id": item, "dx": dx, "dy": dy})

    def _animate_background(self) -> None:
        if not self._animation_running:
            return

        width = max(self.bg_canvas.winfo_width(), 1)
        height = max(self.bg_canvas.winfo_height(), 1)

        for blob in self._blob_items:
            item_id = blob["id"]
            x1, y1, x2, y2 = self.bg_canvas.coords(item_id)
            dx = blob["dx"]
            dy = blob["dy"]

            if x1 <= -40 or x2 >= width + 40:
                blob["dx"] = -dx
                dx = blob["dx"]
            if y1 <= -40 or y2 >= height + 40:
                blob["dy"] = -dy
                dy = blob["dy"]

            self.bg_canvas.move(item_id, dx, dy)

        self.root.after(24, self._animate_background)

    def _pulse_title(self) -> None:
        if not self._animation_running:
            return

        colors = ["#ff6f3c", "#f96332", "#ff8558", "#f96332"]
        self.title_label.configure(fg=colors[self._title_phase % len(colors)])
        self._title_phase += 1
        self.root.after(380, self._pulse_title)

    def _create_tab_create_account(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Create Account")

        body = self._create_card(tab, "Open A New Account")
        body.columnconfigure(1, weight=1)

        ttk.Label(body, text="Customer Name:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.create_name = ttk.Entry(tab, width=40)
        self.create_name = ttk.Entry(body, width=40)
        self.create_name.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ttk.Label(body, text="Phone:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.create_phone = ttk.Entry(body, width=40)
        self.create_phone.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        ttk.Label(body, text="Opening Balance:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.create_opening = ttk.Entry(body, width=40)
        self.create_opening.insert(0, "0")
        self.create_opening.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        ttk.Button(body, text="Create Account", style="Accent.TButton", command=self.create_account).grid(
            row=3, column=1, padx=10, pady=15, sticky="e"
        )

    def _create_tab_deposit(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Deposit")

        body = self._create_card(tab, "Add Funds")
        body.columnconfigure(1, weight=1)

        ttk.Label(body, text="Account Number:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.deposit_account = ttk.Entry(body, width=40)
        self.deposit_account.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ttk.Label(body, text="Amount:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.deposit_amount = ttk.Entry(body, width=40)
        self.deposit_amount.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        ttk.Button(body, text="Deposit", style="Accent.TButton", command=self.deposit).grid(
            row=2, column=1, padx=10, pady=15, sticky="e"
        )

    def _create_tab_withdraw(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Withdraw")

        body = self._create_card(tab, "Withdraw Funds")
        body.columnconfigure(1, weight=1)

        ttk.Label(body, text="Account Number:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.withdraw_account = ttk.Entry(body, width=40)
        self.withdraw_account.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ttk.Label(body, text="Amount:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.withdraw_amount = ttk.Entry(body, width=40)
        self.withdraw_amount.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        ttk.Button(body, text="Withdraw", style="Accent.TButton", command=self.withdraw).grid(
            row=2, column=1, padx=10, pady=15, sticky="e"
        )

    def _create_tab_transfer(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Transfer")

        body = self._create_card(tab, "Transfer Between Accounts")
        body.columnconfigure(1, weight=1)

        ttk.Label(body, text="From Account Number:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.transfer_from = ttk.Entry(body, width=40)
        self.transfer_from.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ttk.Label(body, text="To Account Number:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.transfer_to = ttk.Entry(body, width=40)
        self.transfer_to.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

        ttk.Label(body, text="Amount:").grid(row=2, column=0, padx=10, pady=10, sticky="w")
        self.transfer_amount = ttk.Entry(body, width=40)
        self.transfer_amount.grid(row=2, column=1, padx=10, pady=10, sticky="ew")

        ttk.Button(body, text="Transfer", style="Accent.TButton", command=self.transfer).grid(
            row=3, column=1, padx=10, pady=15, sticky="e"
        )

    def _create_tab_account_details(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Account Details")

        body = self._create_card(tab, "Account Snapshot")
        body.columnconfigure(1, weight=1)

        ttk.Label(body, text="Account Number:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.summary_account = ttk.Entry(body, width=40)
        self.summary_account.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

        ttk.Button(body, text="Fetch Details", style="Secondary.TButton", command=self.show_account_details).grid(
            row=1, column=1, padx=10, pady=10, sticky="e"
        )

        self.summary_text = tk.Text(
            body,
            height=14,
            width=80,
            state="disabled",
            bg="#fffaf0",
            fg=self.palette["text_main"],
            relief="flat",
            padx=12,
            pady=12,
            font=("Poppins", 10),
        )
        self.summary_text.grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")
        body.rowconfigure(2, weight=1)

    def _create_tab_history(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="Transaction History")

        body = self._create_card(tab, "Account Transactions")

        top = ttk.Frame(body)
        top.pack(fill="x", padx=10, pady=10)

        ttk.Label(top, text="Account Number:").pack(side="left")
        self.history_account = ttk.Entry(top, width=30)
        self.history_account.pack(side="left", padx=10)
        ttk.Button(top, text="Load History", style="Secondary.TButton", command=self.show_history).pack(side="left")

        columns = ("time", "type", "amount", "balance", "note")
        self.history_tree = ttk.Treeview(body, columns=columns, show="headings", height=16)

        self.history_tree.heading("time", text="Time")
        self.history_tree.heading("type", text="Type")
        self.history_tree.heading("amount", text="Amount")
        self.history_tree.heading("balance", text="Balance After")
        self.history_tree.heading("note", text="Note")

        self.history_tree.column("time", width=170)
        self.history_tree.column("type", width=120)
        self.history_tree.column("amount", width=90, anchor="e")
        self.history_tree.column("balance", width=110, anchor="e")
        self.history_tree.column("note", width=290)

        self.history_tree.tag_configure("row_even", background="#fff6eb")
        self.history_tree.tag_configure("row_odd", background="#fffaf0")

        self.history_tree.pack(fill="both", expand=True, padx=10, pady=10)

    def _create_tab_all_accounts(self) -> None:
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="All Accounts")

        body = self._create_card(tab, "All Customers")

        ttk.Button(body, text="Refresh Accounts", style="Secondary.TButton", command=self.show_all_accounts).pack(
            anchor="e", padx=10, pady=10
        )

        columns = ("account_number", "name", "phone", "balance")
        self.accounts_tree = ttk.Treeview(body, columns=columns, show="headings", height=16)

        self.accounts_tree.heading("account_number", text="Account #")
        self.accounts_tree.heading("name", text="Name")
        self.accounts_tree.heading("phone", text="Phone")
        self.accounts_tree.heading("balance", text="Balance")

        self.accounts_tree.column("account_number", width=110, anchor="center")
        self.accounts_tree.column("name", width=280)
        self.accounts_tree.column("phone", width=180)
        self.accounts_tree.column("balance", width=120, anchor="e")

        self.accounts_tree.tag_configure("row_even", background="#fff6eb")
        self.accounts_tree.tag_configure("row_odd", background="#fffaf0")

        self.accounts_tree.pack(fill="both", expand=True, padx=10, pady=10)
        self.show_all_accounts()

    def _set_text(self, text_widget: tk.Text, content: str) -> None:
        text_widget.config(state="normal")
        text_widget.delete("1.0", "end")
        text_widget.insert("end", content)
        text_widget.config(state="disabled")

    def _get_amount(self, entry: ttk.Entry, field_name: str) -> float:
        value = entry.get().strip()
        if not value:
            raise ValueError(f"{field_name} is required")
        amount = float(value)
        return amount

    def create_account(self) -> None:
        try:
            name = self.create_name.get().strip()
            phone = self.create_phone.get().strip()
            opening = self._get_amount(self.create_opening, "Opening balance")
            account = self.bank.create_account(name, phone, opening)
            messagebox.showinfo(
                "Success",
                f"Account created successfully. Account Number: {account['account_number']}",
            )
            self.create_name.delete(0, "end")
            self.create_phone.delete(0, "end")
            self.create_opening.delete(0, "end")
            self.create_opening.insert(0, "0")
            self.show_all_accounts()
            self._set_status("New account created successfully", success=True)
        except Exception as error:
            self._set_status(str(error), success=False)
            messagebox.showerror("Error", str(error))

    def deposit(self) -> None:
        try:
            account_no = self.deposit_account.get().strip()
            amount = self._get_amount(self.deposit_amount, "Deposit amount")
            balance = self.bank.deposit(account_no, amount)
            messagebox.showinfo("Success", f"Deposit successful. New balance: {balance:.2f}")
            self.deposit_amount.delete(0, "end")
            self.show_all_accounts()
            self._set_status("Deposit completed", success=True)
        except Exception as error:
            self._set_status(str(error), success=False)
            messagebox.showerror("Error", str(error))

    def withdraw(self) -> None:
        try:
            account_no = self.withdraw_account.get().strip()
            amount = self._get_amount(self.withdraw_amount, "Withdraw amount")
            balance = self.bank.withdraw(account_no, amount)
            messagebox.showinfo("Success", f"Withdraw successful. New balance: {balance:.2f}")
            self.withdraw_amount.delete(0, "end")
            self.show_all_accounts()
            self._set_status("Withdrawal completed", success=True)
        except Exception as error:
            self._set_status(str(error), success=False)
            messagebox.showerror("Error", str(error))

    def transfer(self) -> None:
        try:
            from_account = self.transfer_from.get().strip()
            to_account = self.transfer_to.get().strip()
            amount = self._get_amount(self.transfer_amount, "Transfer amount")
            self.bank.transfer(from_account, to_account, amount)
            messagebox.showinfo("Success", "Transfer successful")
            self.transfer_amount.delete(0, "end")
            self.show_all_accounts()
            self._set_status("Transfer completed", success=True)
        except Exception as error:
            self._set_status(str(error), success=False)
            messagebox.showerror("Error", str(error))

    def show_account_details(self) -> None:
        try:
            account_no = self.summary_account.get().strip()
            summary = self.bank.account_summary(account_no)
            content = (
                f"Account Number: {summary['account_number']}\n"
                f"Name: {summary['name']}\n"
                f"Phone: {summary['phone']}\n"
                f"Balance: {summary['balance']:.2f}\n"
                f"Transactions: {summary['transaction_count']}\n"
            )
            self._set_text(self.summary_text, content)
            self._set_status("Account details loaded", success=True)
        except Exception as error:
            self._set_status(str(error), success=False)
            messagebox.showerror("Error", str(error))

    def show_history(self) -> None:
        try:
            account_no = self.history_account.get().strip()
            transactions = self.bank.transaction_history(account_no)
            self.history_tree.delete(*self.history_tree.get_children())

            for index, tx in enumerate(transactions):
                tag = "row_even" if index % 2 == 0 else "row_odd"
                self.history_tree.insert(
                    "",
                    "end",
                    values=(
                        tx["time"],
                        tx["type"],
                        f"{tx['amount']:.2f}",
                        f"{tx['balance_after']:.2f}",
                        tx["note"],
                    ),
                    tags=(tag,),
                )
            self._set_status("Transaction history loaded", success=True)
        except Exception as error:
            self._set_status(str(error), success=False)
            messagebox.showerror("Error", str(error))

    def show_all_accounts(self) -> None:
        try:
            accounts = self.bank.list_accounts()
            self.accounts_tree.delete(*self.accounts_tree.get_children())
            for index, account in enumerate(accounts):
                tag = "row_even" if index % 2 == 0 else "row_odd"
                self.accounts_tree.insert(
                    "",
                    "end",
                    values=(
                        account["account_number"],
                        account["name"],
                        account["phone"],
                        f"{account['balance']:.2f}",
                    ),
                    tags=(tag,),
                )
            self._set_status("Accounts refreshed", success=True)
        except Exception as error:
            self._set_status(str(error), success=False)
            messagebox.showerror("Error", str(error))


def main() -> None:
    root = tk.Tk()
    BankApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
