import csv
from tkinter import ttk, filedialog, messagebox


def bang(cha, cot, rong, cao=8):
    khung = ttk.Frame(cha)
    khung.pack(fill='both', expand=True, pady=6)
    b = ttk.Treeview(khung, columns=[str(i) for i in range(len(cot))], show='headings', height=cao)
    for i, ten in enumerate(cot):
        b.heading(str(i), text=ten)
        b.column(str(i), width=rong[i], minwidth=rong[i], anchor='center')
    doc = ttk.Scrollbar(khung, command=b.yview)
    ngang = ttk.Scrollbar(khung, orient='horizontal', command=b.xview)
    b.configure(yscrollcommand=doc.set, xscrollcommand=ngang.set)
    khung.columnconfigure(0, weight=1)
    khung.rowconfigure(0, weight=1)
    b.grid(row=0, column=0, sticky='nsew')
    doc.grid(row=0, column=1, sticky='ns')
    ngang.grid(row=1, column=0, sticky='ew')
    b.tag_configure('le', background='#edf4f5')
    return b


def hien(b, ds):
    b.delete(*b.get_children())
    for i, row in enumerate(ds):
        b.insert('', 'end', values=row, tags=('le',) if i % 2 else ())


def xuat(b):
    if not b.get_children():
        messagebox.showinfo('Xuất CSV', 'Chưa có kết quả để xuất.')
        return
    tep = filedialog.asksaveasfilename(defaultextension='.csv', filetypes=[('CSV','*.csv')])
    if tep:
        try:
            with open(tep, 'w', newline='', encoding='utf-8-sig') as f:
                w = csv.writer(f)
                w.writerow([b.heading(c, 'text') for c in b['columns']])
                for item in b.get_children():
                    row = b.item(item, 'values')
                    w.writerow(["'" + v if v.lstrip().startswith(('=', '+', '-', '@')) else v for v in row])
            messagebox.showinfo('Xuất CSV', 'Đã lưu bảng kết quả.')
        except OSError as loi:
            messagebox.showerror('Không thể ghi tệp', str(loi))
