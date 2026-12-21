import csv
import tkinter as tk
from tkinter import messagebox
from ui.app import UngDung


if __name__ == '__main__':
    root = tk.Tk()
    try:
        app = UngDung(root)
    except (OSError, ValueError, csv.Error) as loi:
        messagebox.showerror('Lỗi dữ liệu', str(loi))
        root.destroy()
    else:
        root.mainloop()
        app.pool.shutdown(wait=False, cancel_futures=True)
