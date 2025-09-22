#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import requests
import json
import threading
from datetime import datetime

# Используем надёжный бесплатный API — frankfurter.app
API_BASE = "https://api.frankfurter.app"

class CurrencyConverterApp(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent, padding=(12, 12))
        self.parent = parent
        self.parent.title("Конвертер валют")
        self.parent.geometry("560x380")
        self.parent.minsize(520, 360)

        self.symbols = {}
        self.history = []

        self._create_widgets()
        self._layout()
        self._set_bindings()

        # Загрузка валют в фоновом потоке
        threading.Thread(target=self.load_symbols, daemon=True).start()

    def _create_widgets(self):
        self.lbl_title = ttk.Label(self, text="Конвертер валют", font=("Segoe UI", 16, "bold"))

        self.amount_var = tk.StringVar(value="1.00")
        self.entry_amount = ttk.Entry(self, textvariable=self.amount_var, width=12, justify="right", font=("Segoe UI", 12))

        self.from_var = tk.StringVar()
        self.to_var = tk.StringVar()

        self.combo_from = ttk.Combobox(self, textvariable=self.from_var, state="readonly", width=12, font=("Segoe UI", 11))
        self.combo_to = ttk.Combobox(self, textvariable=self.to_var, state="readonly", width=12, font=("Segoe UI", 11))

        self.btn_swap = ttk.Button(self, text="↔", width=3, command=self.swap_currencies)
        self.btn_convert = ttk.Button(self, text="Конвертировать", command=self.convert)
        self.btn_copy = ttk.Button(self, text="Копировать", command=self.copy_result)
        self.btn_save_history = ttk.Button(self, text="Сохранить историю", command=self.save_history_to_file)

        self.result_var = tk.StringVar(value="—")
        self.lbl_result = ttk.Label(self, textvariable=self.result_var, font=("Segoe UI", 14, "bold"))

        self.status_var = tk.StringVar(value="Загрузка списка валют...")
        self.lbl_status = ttk.Label(self, textvariable=self.status_var, font=("Segoe UI", 9))

        self.history_listbox = tk.Listbox(self, height=8, activestyle="none", font=("Segoe UI", 10))
        self.scroll_history = ttk.Scrollbar(self, orient="vertical", command=self.history_listbox.yview)
        self.history_listbox.configure(yscrollcommand=self.scroll_history.set)

    def _layout(self):
        self.grid(sticky="nsew")
        self.parent.columnconfigure(0, weight=1)
        self.parent.rowconfigure(0, weight=1)

        self.lbl_title.grid(row=0, column=0, columnspan=4, pady=(0, 12), sticky="w")

        ttk.Label(self, text="Сумма:", font=("Segoe UI", 11)).grid(row=1, column=0, sticky="w")
        self.entry_amount.grid(row=1, column=1, sticky="w")

        ttk.Label(self, text="Из:", font=("Segoe UI", 11)).grid(row=2, column=0, sticky="w", pady=(8, 0))
        self.combo_from.grid(row=2, column=1, sticky="w", pady=(8, 0))

        ttk.Label(self, text="В:", font=("Segoe UI", 11)).grid(row=3, column=0, sticky="w", pady=(8, 0))
        self.combo_to.grid(row=3, column=1, sticky="w", pady=(8, 0))

        self.btn_swap.grid(row=2, column=2, rowspan=2, padx=(8, 0))
        self.btn_convert.grid(row=1, column=2, rowspan=2, padx=(8, 0))
        self.btn_copy.grid(row=1, column=3, rowspan=2, padx=(8, 0))
        self.btn_save_history.grid(row=3, column=3, padx=(8, 0))

        ttk.Separator(self, orient="horizontal").grid(row=4, column=0, columnspan=4, sticky="ew", pady=12)

        ttk.Label(self, text="Результат:", font=("Segoe UI", 11)).grid(row=5, column=0, sticky="w")
        self.lbl_result.grid(row=5, column=1, columnspan=3, sticky="w")

        ttk.Label(self, text="История:", font=("Segoe UI", 11)).grid(row=6, column=0, sticky="w", pady=(12, 0))
        self.history_listbox.grid(row=7, column=0, columnspan=3, sticky="nsew", pady=(4, 0))
        self.scroll_history.grid(row=7, column=3, sticky="nsw", pady=(4, 0))

        self.lbl_status.grid(row=8, column=0, columnspan=4, sticky="w", pady=(12, 0))

        for i in range(4):
            self.columnconfigure(i, weight=1)
        self.rowconfigure(7, weight=1)

    def _set_bindings(self):
        self.entry_amount.bind("<Return>", lambda e: self.convert())
        self.history_listbox.bind("<Double-Button-1>", self.on_history_double_click)

    def load_symbols(self):
        """Загружаем список валют с API frankfurter.app"""
        try:
            self.status_var.set("Загружаю список валют...")
            resp = requests.get(f"{API_BASE}/currencies", timeout=10)
            resp.raise_for_status()
            data = resp.json()

            # Проверка: data должен быть словарём
            if not isinstance(data, dict):
                raise ValueError("Ответ от API не является словарём")

            # Формат: {"USD": "US Dollar", "RUB": "Russian Ruble", ...}
            symbols = data

            if not symbols:
                # Резервные валюты
                symbols = {
                    "USD": "US Dollar",
                    "EUR": "Euro",
                    "RUB": "Russian Ruble",
                    "GBP": "British Pound",
                    "JPY": "Japanese Yen"
                }

            self.symbols = symbols
            codes = list(symbols.keys())

            def update_ui():
                self.combo_from["values"] = codes
                self.combo_to["values"] = codes
                self.from_var.set("RUB" if "RUB" in codes else codes[0])
                self.to_var.set("USD" if "USD" in codes else codes[1] if len(codes) > 1 else codes[0])
                self.status_var.set("Готово")
            self.parent.after(0, update_ui)
        except Exception as e:
            self.status_var.set("Ошибка загрузки валют")
            messagebox.showerror("Ошибка", f"Не удалось получить список валют:\n{e}")

    def convert(self):
        amount_str = self.amount_var.get().strip()
        from_curr = self.from_var.get().strip()
        to_curr = self.to_var.get().strip()

        try:
            amount = float(amount_str.replace(",", "."))
        except ValueError:
            messagebox.showwarning("Неверный ввод", "Введите корректную сумму.")
            return

        if not from_curr or not to_curr:
            messagebox.showwarning("Неверный ввод", "Выберите валюту 'Из' и 'В'.")
            return

        self.status_var.set("Выполняю запрос...")
        threading.Thread(target=self._do_convert, args=(amount, from_curr, to_curr), daemon=True).start()

    def _do_convert(self, amount, from_curr, to_curr):
        try:
            url = f"{API_BASE}/latest"
            params = {"from": from_curr, "to": to_curr}

            resp = requests.get(url, params=params, timeout=10)
            resp.raise_for_status()
            data = resp.json()

            # 🔥 ВАЖНО: Проверяем, что data — это словарь
            if not isinstance(data, dict):
                raise ValueError("Ответ от API не является JSON-объектом")

            rates = data.get("rates")

            # 🔥 ВАЖНО: Проверяем, что rates — это словарь
            if not isinstance(rates, dict):
                raise ValueError("Поле 'rates' не является словарём")

            rate = rates.get(to_curr)
            if rate is None:
                raise ValueError(f"Курс не найден для {from_curr} → {to_curr}")

            result = amount * rate
            dt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            pretty = f"{amount:.4f} {from_curr} → {result:.4f} {to_curr}"

            self.parent.after(0, lambda: self._update_result(pretty, dt, from_curr, to_curr, amount, result))

        except Exception as e:
            self.parent.after(0, lambda err=e: self._handle_error(err))

    def _update_result(self, pretty_text, dt, from_curr, to_curr, amount, result):
        self.result_var.set(pretty_text)
        self.status_var.set("Готово")
        entry = {
            "time": dt,
            "from": from_curr,
            "to": to_curr,
            "amount": amount,
            "result": result
        }
        self.history.insert(0, entry)
        self.history_listbox.insert(0, f"{dt} | {pretty_text}")

    def _handle_error(self, err):
        self.status_var.set("Ошибка")
        messagebox.showerror("Ошибка", f"Не удалось выполнить запрос:\n{err}")

    def swap_currencies(self):
        a = self.from_var.get()
        b = self.to_var.get()
        self.from_var.set(b)
        self.to_var.set(a)

    def copy_result(self):
        text = self.result_var.get()
        if not text or text == "—":
            messagebox.showinfo("Копирование", "Результат пуст.")
            return
        self.parent.clipboard_clear()
        self.parent.clipboard_append(text)
        self.status_var.set("Скопировано в буфер обмена")

    def save_history_to_file(self):
        if not self.history:
            messagebox.showinfo("История", "История пуста.")
            return
        fpath = filedialog.asksaveasfilename(defaultextension=".json", filetypes=[("JSON files", "*.json")])
        if not fpath:
            return
        try:
            with open(fpath, "w", encoding="utf-8") as f:
                json.dump(self.history, f, ensure_ascii=False, indent=2)
            messagebox.showinfo("Сохранено", f"История сохранена в {fpath}")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить файл:\n{e}")

    def on_history_double_click(self, event):
        selection = self.history_listbox.curselection()
        if selection:
            index = selection[0]
            value = self.history_listbox.get(index)
            amount_str = value.split(" ")[0]
            self.amount_var.set(amount_str)

def main():
    root = tk.Tk()
    style = ttk.Style()
    try:
        style.theme_use('clam')
    except Exception:
        pass
    app = CurrencyConverterApp(root)
    root.protocol("WM_DELETE_WINDOW", root.destroy)
    root.mainloop()

if __name__ == "__main__":
    main()