import json, os, webbrowser
from tkinter import filedialog
import win32com.client

CONFIG_FILE = "config.txt"
DB_NAME = "storage_data_v5.json"

def get_save_directory():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
            p = f.read().strip()
            if os.path.exists(p): return p
    folder = filedialog.askdirectory(title="Выберите папку для базы ячеек")
    if folder:
        path = os.path.join(folder, "данные ячеек")
        if not os.path.exists(path): os.makedirs(path)
        with open(CONFIG_FILE, 'w', encoding='utf-8') as f: f.write(path)
        return path
    return None

def load_data(folder):
    path = os.path.join(folder, DB_NAME)
    if os.path.exists(path):
        try:
            with open(path, 'r', encoding='utf-8') as f: 
                return json.load(f)
        except json.JSONDecodeError:
            pass
            
    return {
        "sections": [
            {"name": "Основное хранение", "cells": [{"cell_id": "1-1", "order_id": "", "note": ""} for _ in range(12)]},
            {"name": "Уличное хранение", "cells": [{"cell_id": "У-1", "order_id": "", "note": ""} for _ in range(8)]},
            {"name": "Прочее", "cells": [{"cell_id": "Р-1", "order_id": "", "note": ""} for _ in range(4)]}
        ]
    }

def save_data(data, folder):
    if not folder: return
    try:
        with open(os.path.join(folder, DB_NAME), 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)
    except Exception as e:
        print(f"Ошибка сохранения: {e}")

def open_order_link(oid):
    if oid:
        url = f"https://mos-terminal.api.lenta.com/order/{oid}"
        webbrowser.open(url)

def process_orders_excel(file_path, data):
    excel = win32com.client.Dispatch("Excel.Application")
    excel.Visible = False
    excel.DisplayAlerts = False
    
    try:
        wb = excel.Workbooks.Open(os.path.abspath(file_path))
        ws = wb.Worksheets(1)
        
        ws.Columns(5).Insert(-4163)
        
        header_cell = ws.Cells(4, 5)
        header_cell.Value = "Номер ячейки"
        
        source_style = ws.Cells(4, 4)
        source_style.Copy()
        header_cell.PasteSpecial(-4122)
        ws.Application.CutCopyMode = False
        
        order_map = {}
        for section in data["sections"]:
            for cell in section["cells"]:
                oid = str(cell["order_id"]).strip()
                if oid:
                    if oid not in order_map:
                        order_map[oid] = []
                    order_map[oid].append(cell["cell_id"])
        
        last_row = ws.Cells(ws.Rows.Count, 4).End(-4162).Row
        
        for i in range(5, last_row + 1):
            order_val = str(ws.Cells(i, 4).Value or "").strip()
            
            if order_val and order_val in order_map:
                cells_str = ", ".join(order_map[order_val])
                ws.Cells(i, 5).Value = cells_str
        
        dir_name = os.path.dirname(file_path)
        base_name = os.path.splitext(os.path.basename(file_path))[0]
        save_path = os.path.join(dir_name, f"{base_name}_С_ЯЧЕЙКАМИ.xlsx")
        
        wb.SaveAs(os.path.abspath(save_path))
        wb.Close(False)
        return save_path
        
    except Exception as e:
        print(f"Ошибка обработки Excel: {e}")
        return None
    finally:
        excel.Quit()
