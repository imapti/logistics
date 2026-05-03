import os, sys, tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import pyperclip
import time

# Настройка путей
current_dir = os.path.dirname(os.path.abspath(__file__))
if current_dir not in sys.path: sys.path.append(current_dir)

import print_engine, reestr_engine, storage_engine

APP_VERSION = "7.13 Stable"
BG_COLOR = "#ffe5b4" 

class LogisticsApp:
    def __init__(self, root):
        self.root = root
        self.root.title(f"Логистический Ассистент v{APP_VERSION}")
        self.root.state('zoomed')
        
        self.db_folder = None
        self.data = None
        self.current_module = "none"
        self.last_width = 0
        self.cell_widgets = {}

        self.duplex_var = tk.IntVar(value=0)
        self.fit_var = tk.IntVar(value=0)

        # Sidebar
        self.sidebar = tk.Frame(self.root, bg="#2c3e50", width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        tk.Label(self.sidebar, text="МЕНЮ", font=("Arial", 18, "bold"), bg="#2c3e50", fg="#ecf0f1", pady=40).pack()
        self.btn_print = self.create_nav_btn("МАССОВАЯ ПЕЧАТЬ", self.show_print_module)
        self.btn_reestr = self.create_nav_btn("РЕЕСТР ДЛЯ ТК", self.show_reestr_module)
        self.btn_storage = self.create_nav_btn("ЯЧЕЕЧНОЕ ХРАНЕНИЕ", self.show_storage_module)

        self.main_area = tk.Frame(self.root, bg=BG_COLOR)
        self.main_area.pack(side="right", expand=True, fill="both")

        # ИСПРАВЛЕНИЕ: Используем только стандартные события и универсальный обработчик
        self.root.bind_all("<Control-v>", self.handle_paste_shortcut)
        # Убрана problematic binding: self.root.bind_all("<Control-м>", ...)
        # Вместо этого используем общий перехватчик клавиш
        self.root.bind_all("<Key>", self.universal_key_handler)
        
        self.root.bind_all("<Button-1>", self.global_click_handler)
        self.root.bind("<Configure>", self.on_resize)
        
        self.show_print_module()

    def universal_key_handler(self, event):
        """Универсальный обработчик для Ctrl+V на любой раскладке"""
        # Проверяем, нажат ли Ctrl (флаг 0x0004)
        if event.state & 0x0004:
            # Проверяем keycode клавиши V (92 в скан-кодах Windows для V/M)
            # Или просто проверяем символ, если он 'v', 'V', 'м', 'М'
            if event.keysym.lower() == 'v' or event.char.lower() == 'в' or event.char.lower() == 'м':
                widget = self.root.focus_get()
                if isinstance(widget, (tk.Entry, tk.Text)):
                    try:
                        text = pyperclip.paste()
                        widget.insert(tk.INSERT, text)
                        return "break" # Прерываем стандартную обработку
                    except Exception as e:
                        pass
        return None

    def handle_paste_shortcut(self, event):
        """Обработчик для явного Ctrl+V (английская раскладка)"""
        widget = self.root.focus_get()
        if isinstance(widget, (tk.Entry, tk.Text)):
            try:
                text = pyperclip.paste()
                widget.insert(tk.INSERT, text)
                return "break"
            except Exception as e:
                pass
        return None

    def create_nav_btn(self, text, command):
        btn = tk.Button(self.sidebar, text=text, command=command, bg="#34495e", fg="white", 
                        font=("Arial", 11, "bold"), relief="flat", pady=15, cursor="hand2")
        btn.pack(fill="x", padx=15, pady=5)
        return btn

    def global_click_handler(self, event):
        if self.current_module == "storage": self.reset_highlights()

    def add_magic_footer(self, parent):
        tk.Label(parent, text="Создано магией команды логистики", 
                 font=("Arial", 10, "italic"), bg=BG_COLOR, fg="#7f8c8d").pack(side="bottom", pady=15)

    def on_resize(self, e):
        if self.current_module == "storage":
            w = self.root.winfo_width()
            if abs(w - self.last_width) > 30:
                self.last_width = w
                self.render_storage()

    def clear_main(self):
        self.current_module = "transition"
        for w in self.main_area.winfo_children(): w.destroy()

    def update_colors(self, active):
        for b in [self.btn_print, self.btn_reestr, self.btn_storage]: b.config(bg="#34495e")
        active.config(bg="#1abc9c")

    def quick_paste(self, widget):
        try:
            text = pyperclip.paste()
            if isinstance(widget, tk.Entry):
                widget.insert(tk.INSERT, text)
            elif isinstance(widget, tk.Text):
                widget.insert(tk.INSERT, text)
        except: pass

    # --- МОДУЛЬ 1: ПЕЧАТЬ ---
    def show_print_module(self):
        self.clear_main(); self.current_module = "print"; self.update_colors(self.btn_print)
        tk.Label(self.main_area, text="Массовая печать документов", font=("Arial", 26, "bold"), bg=BG_COLOR).pack(pady=40)
        p_frame = tk.Frame(self.main_area, bg=BG_COLOR); p_frame.pack(pady=10, fill="x")
        sub_row = tk.Frame(p_frame, bg=BG_COLOR); sub_row.pack(anchor="center")
        self.folder_ent = tk.Entry(sub_row, font=("Arial", 16), width=45, bd=1, relief="solid"); self.folder_ent.pack(side="left", ipady=8)
        tk.Button(sub_row, text="ОБЗОР ПАПКИ", bg="#34495e", fg="white", font=("Arial", 10, "bold"), padx=15,
                  command=lambda: [self.folder_ent.delete(0, tk.END), self.folder_ent.insert(0, filedialog.askdirectory())]).pack(side="left", padx=10, ipady=5)
        opt_frame = tk.Frame(self.main_area, bg=BG_COLOR); opt_frame.pack(pady=20)
        tk.Checkbutton(opt_frame, text="Двусторонняя печать", variable=self.duplex_var, font=("Arial", 12, "bold"), bg=BG_COLOR, fg="#c0392b").pack(side="left", padx=20)
        tk.Checkbutton(opt_frame, text="Вписать на одну страницу", variable=self.fit_var, font=("Arial", 12, "bold"), bg=BG_COLOR, fg="#2980b9").pack(side="left", padx=20)
        tk.Label(self.main_area, text="Количество копий:", font=("Arial", 16, "bold"), bg=BG_COLOR).pack(pady=(20, 5))
        c_frame = tk.Frame(self.main_area, bg=BG_COLOR); c_frame.pack()
        tk.Button(c_frame, text="-", font=("Arial", 20, "bold"), width=4, bg="#bdc3c7", command=self.dec_copies).pack(side="left")
        self.copies_ent = tk.Entry(c_frame, font=("Arial", 22, "bold"), width=6, justify="center"); self.copies_ent.insert(0, "1"); self.copies_ent.pack(side="left", padx=15)
        tk.Button(c_frame, text="+", font=("Arial", 20, "bold"), width=4, bg="#bdc3c7", command=self.inc_copies).pack(side="left")
        tk.Button(self.main_area, text="ЗАПУСТИТЬ ПЕЧАТЬ", bg="#27ae60", fg="white", font=("Arial", 20, "bold"), padx=80, pady=25, 
                  command=self.start_mass_print).pack(pady=40)
        self.add_magic_footer(self.main_area)

    def inc_copies(self):
        try:
            v = int(self.copies_ent.get() or 0); self.copies_ent.delete(0, tk.END); self.copies_ent.insert(0, str(v+1))
        except: pass
    def dec_copies(self):
        try:
            v = int(self.copies_ent.get() or 0); 
            if v > 1: self.copies_ent.delete(0, tk.END); self.copies_ent.insert(0, str(v-1))
        except: pass

    def start_mass_print(self):
        try:
            print_engine.run_mass_print(self.folder_ent.get(), int(self.copies_ent.get() or 1), bool(self.duplex_var.get()), bool(self.fit_var.get()))
            messagebox.showinfo("Готово", "Печать завершена!")
        except Exception as e: messagebox.showerror("Ошибка", str(e))

    # --- МОДУЛЬ 2: РЕЕСТР ---
    def show_reestr_module(self):
        self.clear_main(); self.current_module = "reestr"; self.update_colors(self.btn_reestr)
        tk.Label(self.main_area, text="Реестр для ТК", font=("Arial", 26, "bold"), bg=BG_COLOR).pack(pady=30)
        
        r_frame = tk.Frame(self.main_area, bg=BG_COLOR); r_frame.pack(pady=10, fill="x")
        
        def create_row(label_text, entry_holder):
            row = tk.Frame(r_frame, bg=BG_COLOR); row.pack(pady=8, anchor="center")
            tk.Label(row, text=label_text, font=("Arial", 13, "bold"), bg=BG_COLOR, width=38, anchor="e").pack(side="left", padx=5)
            ent = tk.Entry(row, font=("Arial", 13), width=35); ent.pack(side="left", ipady=5)
            tk.Button(row, text="ОБЗОР", bg="#34495e", fg="white", width=10, font=("Arial", 9, "bold"), 
                      command=lambda e=ent: [e.delete(0, tk.END), e.insert(0, filedialog.askopenfilename())]).pack(side="left", padx=10, ipady=2)
            entry_holder.append(ent)
            return ent

        tk.Label(self.main_area, text="--- Основная обработка реестров ---", font=("Arial", 14, "italic"), bg=BG_COLOR).pack(pady=(20,5))
        self.e1 = tk.Entry(r_frame, font=("Arial", 13), width=35); self.e1.pack(ipady=5)
        tk.Button(r_frame, text="ОБЗОР: Реестр из МОС", bg="#34495e", fg="white", font=("Arial", 9, "bold"), 
                  command=lambda: [self.e1.delete(0, tk.END), self.e1.insert(0, filedialog.askopenfilename())]).pack(pady=5, ipady=2)
        
        self.e2 = tk.Entry(r_frame, font=("Arial", 13), width=35); self.e2.pack(ipady=5)
        tk.Button(r_frame, text="ОБЗОР: Второй реестр", bg="#34495e", fg="white", font=("Arial", 9, "bold"), 
                  command=lambda: [self.e2.delete(0, tk.END), self.e2.insert(0, filedialog.askopenfilename())]).pack(pady=5, ipady=2)

        tk.Button(self.main_area, text="ЗАПУСТИТЬ ОБРАБОТКУ (Объединение)", bg="#2980b9", fg="white", font=("Arial", 16, "bold"), padx=50, pady=15, 
                  command=lambda: reestr_engine.run_reestr_process(self.e1.get(), self.e2.get(), APP_VERSION)).pack(pady=15)

        tk.Label(self.main_area, text="--- Проверка перед погрузкой ---", font=("Arial", 14, "italic"), bg=BG_COLOR).pack(pady=(30,5))
        
        self.route_ent = tk.Entry(self.main_area, font=("Arial", 13), width=40); self.route_ent.pack(ipady=5)
        tk.Button(self.main_area, text="ОБЗОР: Итоговый реестр (Маршрутизация)", bg="#8e44ad", fg="white", font=("Arial", 10, "bold"), 
                  command=lambda: [self.route_ent.delete(0, tk.END), self.route_ent.insert(0, filedialog.askopenfilename())]).pack(pady=5, ipady=3)
        
        self.load_ent = tk.Entry(self.main_area, font=("Arial", 13), width=40); self.load_ent.pack(ipady=5)
        tk.Button(self.main_area, text="ОБЗОР: Реестр перед погрузкой", bg="#d35400", fg="white", font=("Arial", 10, "bold"), 
                  command=lambda: [self.load_ent.delete(0, tk.END), self.load_ent.insert(0, filedialog.askopenfilename())]).pack(pady=5, ipady=3)

        tk.Button(self.main_area, text="ПРОВЕРИТЬ РАСХОЖДЕНИЯ", bg="#c0392b", fg="white", font=("Arial", 18, "bold"), padx=60, pady=20, 
                  command=self.check_dispatch_discrepancies).pack(pady=20)

        self.add_magic_footer(self.main_area)

    def check_dispatch_discrepancies(self):
        f1 = self.route_ent.get().strip()
        f2 = self.load_ent.get().strip()
        
        if not f1 or not f2:
            messagebox.showwarning("Внимание", "Выберите оба файла для проверки!")
            return
        
        if not os.path.exists(f1) or not os.path.exists(f2):
            messagebox.showerror("Ошибка", "Один или оба файла не найдены!")
            return

        try:
            missing_orders = reestr_engine.check_missing_orders(f1, f2)
            self.show_discrepancy_result(missing_orders)
        except Exception as e:
            messagebox.showerror("Ошибка при проверке", str(e))

    def show_discrepancy_result(self, missing_orders):
        """Создает окно с возможностью копирования списка заказов"""
        top = tk.Toplevel(self.root)
        top.title("Результаты проверки")
        top.geometry("500x400")
        top.grab_set() # Модальное окно

        if missing_orders:
            tk.Label(top, text="ВНИМАНИЕ: НАЙДЕНЫ РАСХОЖДЕНИЯ!", font=("Arial", 14, "bold"), fg="red").pack(pady=10)
            tk.Label(top, text="Следующие заказы есть в маршрутизации, но нет в погрузке:", font=("Arial", 10), wraplength=450).pack()
            
            # Текстовое поле для удобного копирования
            text_widget = tk.Text(top, height=15, width=60, font=("Consolas", 10))
            text_widget.pack(pady=10, padx=10, fill="both", expand=True)
            
            orders_str = "\n".join(missing_orders)
            text_widget.insert("1.0", orders_str)
            
            # Кнопка копирования
            def copy_to_clipboard():
                try:
                    pyperclip.copy(orders_str)
                    messagebox.showinfo("Успех", "Список скопирован в буфер обмена!")
                except:
                    messagebox.showerror("Ошибка", "Не удалось скопировать в буфер обмена.")

            tk.Button(top, text="КОПИРОВАТЬ СПИСОК", bg="#2980b9", fg="white", font=("Arial", 10, "bold"), command=copy_to_clipboard).pack(pady=5)
        else:
            tk.Label(top, text="РАСХОЖДЕНИЙ НЕТ", font=("Arial", 16, "bold"), fg="green").pack(pady=20)
            tk.Label(top, text="Количество строк и состав заказов совпадают.", font=("Arial", 12)).pack()

        tk.Button(top, text="ЗАКРЫТЬ", command=top.destroy, bg="#95a5a6", fg="white", font=("Arial", 10, "bold"), width=15).pack(pady=10)

    # --- МОДУЛЬ 3: ХРАНЕНИЕ ---
    def show_storage_module(self):
        if not self.db_folder:
            self.db_folder = storage_engine.get_save_directory()
            if not self.db_folder: return
            self.data = storage_engine.load_data(self.db_folder)
        self.clear_main(); self.current_module = "storage"; self.update_colors(self.btn_storage)
        top = tk.Frame(self.main_area, bg=BG_COLOR, pady=10); top.pack(fill="x", anchor="nw")
        self.search_ent = tk.Entry(top, font=("Arial", 14), width=30, bd=1, relief="solid"); self.search_ent.pack(side="left", padx=(20, 0), ipady=5)
        tk.Button(top, text="ВСТАВИТЬ", bg="#f39c12", fg="white", font=("Arial", 10, "bold"), command=lambda: self.quick_paste(self.search_ent)).pack(side="left", padx=5, ipady=3)
        tk.Button(top, text="ПОИСК ПО НОМЕРУ ЗАКАЗА", bg="#3498db", fg="white", font=("Arial", 10, "bold"), command=self.search_order).pack(side="left", padx=5, ipady=3)
        tk.Button(top, text="ЗАГРУЗИТЬ EXCEL И НАЙТИ ЯЧЕЙКИ", bg="#8e44ad", fg="white", font=("Arial", 10, "bold"), command=self.process_excel_orders).pack(side="left", padx=20, ipady=3)

        container = tk.Frame(self.main_area, bg=BG_COLOR); container.pack(expand=True, fill="both")
        self.canvas = tk.Canvas(container, bg=BG_COLOR, highlightthickness=0); self.scroll_frame = tk.Frame(self.canvas, bg=BG_COLOR)
        sb = tk.Scrollbar(container, command=self.canvas.yview); self.canvas.configure(yscrollcommand=sb.set)
        self.canvas.pack(side="left", expand=True, fill="both"); sb.pack(side="right", fill="y")
        self.canvas_frame_id = self.canvas.create_window((0,0), window=self.scroll_frame, anchor="nw")
        self.scroll_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.canvas_frame_id, width=e.width))
        self.root.bind_all("<MouseWheel>", lambda e: self.canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        self.render_storage(); self.add_magic_footer(self.main_area)

    def process_excel_orders(self):
        file_path = filedialog.askopenfilename(filetypes=[("Excel files", "*.xlsx *.xls")])
        if not file_path: return
        
        try:
            result_file = storage_engine.process_orders_excel(file_path, self.data)
            if result_file:
                os.startfile(result_file)
                messagebox.showinfo("Успех", f"Файл обработан и открыт!\nСохранен как:\n{os.path.basename(result_file)}")
            else:
                messagebox.showerror("Ошибка", "Не удалось создать файл.")
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось обработать файл:\n{str(e)}")

    def reset_highlights(self):
        for w in self.cell_widgets.values(): 
            try: w.config(highlightthickness=0)
            except: pass

    def search_order(self):
        self.reset_highlights()
        q = self.search_ent.get().strip()
        if not q: return
        
        found_info = []
        for s_idx, section in enumerate(self.data["sections"]):
            for c_idx, cell in enumerate(section["cells"]):
                if cell["order_id"] == q:
                    key = f"{s_idx}_{c_idx}"
                    if key in self.cell_widgets:
                        self.cell_widgets[key].config(highlightbackground="red", highlightthickness=4)
                    found_info.append(f"{section['name']}: {cell['cell_id']}")
        
        if found_info:
            top = tk.Toplevel(self.root); top.title("Найдено"); top.geometry("600x400")
            tk.Label(top, text="ЗАКАЗ НАЙДЕН!", font=("Arial", 20, "bold"), fg="red").pack(pady=20)
            tk.Label(top, text="\n".join(found_info), font=("Arial", 16, "bold"), justify="center").pack(pady=10)
            tk.Button(top, text="ОК", font=("Arial", 12, "bold"), width=15, command=top.destroy).pack(side="bottom", pady=20)
        else:
            messagebox.showwarning("Поиск", "Заказ не найден!")

    def render_storage(self):
        if self.current_module != "storage" or not self.canvas: return
        for w in self.scroll_frame.winfo_children(): w.destroy()
        self.cell_widgets = {} 
        cols = max(1, (self.main_area.winfo_width() - 60) // 230) 
        
        existing_cell_ids = set()
        for section in self.data["sections"]:
            for cell in section["cells"]:
                if cell["cell_id"]: existing_cell_ids.add(cell["cell_id"])

        for s_idx, section in enumerate(self.data["sections"]):
            tk.Frame(self.scroll_frame, bg="black", height=2).pack(fill="x", pady=(10,0))
            head = tk.Frame(self.scroll_frame, bg="#34495e", pady=3); head.pack(fill="x")
            lbl_head = tk.Label(head, text=f" {section['name']}", font=("Arial", 12, "bold"), fg="white", bg="#34495e", cursor="hand2")
            lbl_head.pack(side="left", padx=10); lbl_head.bind("<Button-1>", lambda e, si=s_idx: self.rename_section(si))
            tk.Button(head, text="[ + ] ДОБАВИТЬ ЯЧЕЙКУ", bg="#27ae60", fg="white", font=("Arial", 8, "bold"), command=lambda si=s_idx: self.add_cell(si)).pack(side="right", padx=5)
            tk.Button(head, text="[ - ] УДАЛИТЬ ЯЧЕЙКУ", bg="#c0392b", fg="white", font=("Arial", 8, "bold"), command=lambda si=s_idx: self.confirm_remove_cell(si)).pack(side="right", padx=5)
            grid_f = tk.Frame(self.scroll_frame, bg=BG_COLOR); grid_f.pack(fill="x", padx=10, pady=10)
            for c_idx, cell in enumerate(section["cells"]):
                box = tk.Frame(grid_f, bg="#2c3e50", padx=1, pady=1, highlightthickness=0); box.grid(row=c_idx//cols, column=c_idx%cols, padx=12, pady=12)
                self.cell_widgets[f"{s_idx}_{c_idx}"] = box
                hdr = tk.Frame(box, bg="#ecf0f1"); hdr.pack(fill="x")
                tk.Button(hdr, text="<", font=("Arial", 8), width=3, command=lambda si=s_idx, ci=c_idx: self.move_cell(si, ci, -1)).pack(side="left")
                
                tk.Button(hdr, text=f"Ячейка №{cell['cell_id']}", font=("Arial", 9, "bold"), bg="#ecf0f1", relief="flat", 
                          command=lambda si=s_idx, ci=c_idx, ex=existing_cell_ids: self.rename_cell(si, ci, ex)).pack(side="left", expand=True, fill="x")
                
                tk.Button(hdr, text=">", font=("Arial", 8), width=3, command=lambda si=s_idx, ci=c_idx: self.move_cell(si, ci, 1)).pack(side="right")
                mid = tk.Frame(box, bg="#2c3e50"); mid.pack()
                
                def on_order_click(oid):
                    if oid: storage_engine.open_order_link(oid)

                if cell["order_id"]:
                    btn = tk.Button(mid, text=cell["order_id"], bg="#3498db", fg="white", 
                                    font=("Arial", 12, "bold"), width=15, height=2, relief="flat",
                                    command=lambda oid=cell["order_id"]: on_order_click(oid),
                                    cursor="hand2")
                else:
                    btn = tk.Button(mid, text="ПУСТО", bg="#2ecc71", fg="white", 
                                    font=("Arial", 12, "bold"), width=15, height=2, relief="flat")
                btn.pack(side="left")
                
                tk.Button(mid, text="i", bg="#f1c40f" if cell.get("note") else "#bdc3c7", font=("Arial", 10, "bold"), width=3, height=2, command=lambda si=s_idx, ci=c_idx: self.edit_note(si, ci)).pack(side="right")
                tk.Button(box, text="ОЧИСТИТЬ" if cell["order_id"] else "ПРИСВОИТЬ", bg="#e74c3c" if cell["order_id"] else "#f39c12", fg="white", font=("Arial", 9), command=lambda si=s_idx, ci=c_idx, f=bool(cell["order_id"]): self.confirm_clear_cell(si, ci) if f else self.assign_cell(si, ci)).pack(fill="x")

    def edit_note(self, si, ci):
        item = self.data["sections"][si]["cells"][ci]
        win = tk.Toplevel(self.root); win.title("Заметка"); win.geometry("550x500"); win.grab_set()
        txt = tk.Text(win, height=18, width=60, font=("Arial", 10)); txt.insert("1.0", item.get("note", "")); txt.pack(pady=10, padx=10)
        btn_f = tk.Frame(win); btn_f.pack(pady=10)
        tk.Button(btn_f, text="ВСТАВИТЬ", bg="#f39c12", fg="white", font=("Arial", 10, "bold"), command=lambda: self.quick_paste(txt)).pack(side="left", padx=10)
        tk.Button(btn_f, text="СОХРАНИТЬ", bg="#27ae60", fg="white", font=("Arial", 10, "bold"), command=lambda: self.save_note(si, ci, txt.get("1.0", tk.END).strip(), win)).pack(side="left", padx=10)

    def save_note(self, si, ci, val, win):
        self.data["sections"][si]["cells"][ci]["note"] = val; self.save_refresh(); win.destroy()

    def assign_cell(self, si, ci):
        win = tk.Toplevel(self.root); win.title("Номер заказа"); win.geometry("450x180"); win.grab_set()
        e = tk.Entry(win, font=("Arial", 14), width=22); e.pack(pady=20)
        tk.Button(win, text="ВСТАВИТЬ", bg="#f39c12", fg="white", font=("Arial", 9, "bold"), command=lambda: self.quick_paste(e)).pack()
        tk.Button(win, text="ПРИСВОИТЬ", bg="#27ae60", fg="white", font=("Arial", 11, "bold"), command=lambda: [self.data["sections"][si]["cells"][ci].update({"order_id": e.get().strip()}), self.save_refresh(), win.destroy()]).pack(pady=15)

    def confirm_remove_cell(self, si):
        if self.data["sections"][si]["cells"] and messagebox.askyesno("Удаление", "Удалить ячейку?"):
            self.data["sections"][si]["cells"].pop(); self.save_refresh()
            
    def confirm_clear_cell(self, si, ci):
        if messagebox.askyesno("Очистка", "Очистить ячейку?"):
            self.data["sections"][si]["cells"][ci]["order_id"] = ""; self.save_refresh()
            
    def move_cell(self, si, ci, s):
        t = ci + s
        if 0 <= t < len(self.data["sections"][si]["cells"]):
            self.data["sections"][si]["cells"][ci], self.data["sections"][si]["cells"][t] = self.data["sections"][si]["cells"][t], self.data["sections"][si]["cells"][ci]; self.save_refresh()
            
    def rename_section(self, si):
        r = simpledialog.askstring("Блок", "Имя:", initialvalue=self.data["sections"][si]["name"])
        if r: self.data["sections"][si]["name"] = r; self.save_refresh()
        
    def rename_cell(self, si, ci, existing_ids):
        current_id = self.data["sections"][si]["cells"][ci]["cell_id"]
        r = simpledialog.askstring("Ячейка", "Имя:", initialvalue=current_id)
        if r:
            r = r.strip()
            if r != current_id and r in existing_ids:
                messagebox.showerror("Ошибка", f"Ячейка с именем '{r}' уже существует! Имена должны быть уникальными.")
                return
            self.data["sections"][si]["cells"][ci]["cell_id"] = r
            self.save_refresh()
            
    def add_cell(self, si):
        base_id = "NEW"
        counter = 1
        all_ids = [c["cell_id"] for s in self.data["sections"] for c in s["cells"]]
        while f"{base_id}-{counter}" in all_ids:
            counter += 1
        new_id = f"{base_id}-{counter}"
        
        self.data["sections"][si]["cells"].append({"cell_id": new_id, "order_id": "", "note": ""})
        self.save_refresh()

    def save_refresh(self): storage_engine.save_data(self.data, self.db_folder); self.render_storage()

if __name__ == "__main__":
    root = tk.Tk(); app = LogisticsApp(root); root.mainloop()
