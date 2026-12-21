from core.dong_gop import ket_hop, nam_hoc, ma_an_danh, luu_diem, TEP
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv
import sqlite3
from core import lich_su
from core.du_lieu import doc, tao, so_nguyen, MAU
from core.knn import CACH, KIEU, du_doan
from core.quy_tac import CHU, doc_so, tong_diem, diem_chu, NGHI_TOI_DA
from core.trinh_bay import tom_tat, bang_moc, so_sanh
from core.danh_gia import danh_gia
from .bang import bang, hien, xuat


def dong(cha):
    frame=ttk.Frame(cha)
    frame.pack(fill='x',pady=3)
    return frame


def nut(cha,ten,lenh,chinh=False):
    n=ttk.Button(cha,text=ten,command=lenh,style='Go.TButton' if chinh else 'TButton')
    n.pack(side='left',padx=3)
    return n


def nhan(cha,chu='',dam=False):
    n=ttk.Label(cha,text=chu,style='Big.TLabel' if dam else 'TLabel',justify='left')
    n.pack(anchor='w',pady=3)
    return n


class UngDung:
    def __init__(self,root):
        self.root=root
        self.pool=ThreadPoolExecutor(max_workers=1)
        self.ds=ket_hop()
        self.tep=MAU
        root.title('KNN • Dự đoán điểm học phần')
        root.geometry(f'{min(1190,root.winfo_screenwidth()-30)}x{min(800,root.winfo_screenheight()-75)}')
        root.minsize(910,615)
        s=ttk.Style()
        s.theme_use('clam')
        s.configure('.',font=('Segoe UI',10),background='#f3f6f8',foreground='#183649')
        s.configure('TNotebook.Tab',padding=(12,7))
        s.map('TNotebook.Tab',background=[('selected','#ffffff')])
        s.configure('TButton',padding=(8,5))
        s.configure('Go.TButton',background='#11685e',foreground='white')
        s.map('Go.TButton',background=[('active','#174a4a')])
        s.configure('Big.TLabel',font=('Segoe UI',13,'bold'),foreground='#10635a')
        s.configure('Treeview',rowheight=25,fieldbackground='white',background='white')
        s.configure('Treeview.Heading',padding=4,background='#dce7ed')
        self.head=tk.Label(root,bg='#14384b',fg='white',anchor='w',padx=16,pady=9,font=('Segoe UI',13,'bold'))
        self.head.pack(fill='x')
        self.tab=ttk.Notebook(root)
        self.tab.pack(fill='both',expand=True,padx=9,pady=8)
        self.f={}
        self.du_bao()
        self.doi_chieu()
        self.du_lieu()
        self.kiem_tra()
        self.lich()
        self.cap_nhat()

    def trang(self,ten):
        t=ttk.Frame(self.tab,padding=9)
        self.tab.add(t,text=ten)
        return t

    def du_bao(self):
        t=self.trang('Dự đoán')
        left=ttk.Frame(t)
        left.pack(side='left',fill='y',padx=(0,12))
        self.gan_ky=tk.BooleanVar(value=False)
        for i,(ten,mac_dinh,ds) in enumerate([
            ('Học phần','',[]),('Năm học','2026–2027',None),('Học kỳ','1',['1','2','3']),
            ('TX1','7',None),('TX2','8',None),('Số tiết nghỉ','4',None),
            ('GPA hệ 4','3.0',None),('K','5',None),('Độ đo',CACH[0],CACH),('Trọng số',KIEU[0],KIEU)]):
            ttk.Label(left,text=ten).grid(row=i,column=0,sticky='w',padx=(0,6),pady=5)
            var=tk.StringVar(value=mac_dinh)
            self.f[ten]=var
            if ds is None:
                o=ttk.Entry(left,textvariable=var,width=19)
            else:
                o=ttk.Combobox(left,values=ds,state='readonly',textvariable=var,width=17)
            o.grid(row=i,column=1,sticky='ew',pady=3)
            if not i:
                self.mon=o
        ttk.Checkbutton(left,variable=self.gan_ky,text='Chỉ kỳ trước gần nhất').grid(row=10,columnspan=2,sticky='w',pady=5)
        ttk.Button(left,text='Dự đoán và lưu',style='Go.TButton',command=self.tinh).grid(row=11,columnspan=2,sticky='ew',pady=3)
        ttk.Button(left,text='Xem sinh viên tương tự',command=lambda:self.tab.select(1)).grid(row=12,columnspan=2,sticky='ew')
        ttk.Button(left,text='Người dùng tiếp theo',command=self.nguoi_moi).grid(row=13,columnspan=2,sticky='ew',pady=4)
        right=ttk.Frame(t)
        right.pack(fill='both',expand=True)
        self.td=nhan(right,dam=True)
        self.thong_tin=nhan(right)
        self.mo_ta=nhan(right)
        for label in (self.td,self.thong_tin,self.mo_ta):
            label.configure(wraplength=570)
        foot=ttk.Frame(right)
        foot.pack(side='bottom',fill='x')
        nhan(foot,'Thi theo bước 0,1. Chênh lệch = dự đoán − mốc cần đạt. Tổng dưới 4 là F.')
        d=dong(foot)
        ttk.Label(d,text='Điểm thi của bạn').pack(side='left')
        self.thu=ttk.Entry(d,width=6)
        self.thu.pack(side='left',padx=6)
        ttk.Label(d,text='Mã ẩn danh').pack(side='left')
        self.ma=ttk.Entry(d,width=16)
        self.ma.pack(side='left',padx=6)
        nhan(foot,'Chưa thi thì để trống. Có điểm thật, bấm Dự đoán và lưu để thêm vào CSV dùng chung.')
        self.kq_thu=nhan(foot,'Bỏ trống mã để tự tạo. Dùng lại mã của mình để loại hồ sơ bản thân.')
        self.kq_thu.config(wraplength=555,foreground='#10635a')
        self.moc=bang(right,['Mục tiêu','Tổng cần đạt','Thi tối thiểu','Chênh lệch'],[92,116,118,114],7)

    def doi_chieu(self):
        t=self.trang('So sánh sinh viên')
        self.so=nhan(t,dam=True)
        self.so.configure(wraplength=850)
        nhan(t,'Δ = bạn trừ sinh viên cũ. Điểm thi và tổng của bạn là dự đoán. d càng nhỏ thì hồ sơ càng giống.')
        nut(dong(t),'Xuất bảng CSV',lambda:xuat(self.bang_gan))
        self.bang_gan=bang(t,['Mã SV','Học kỳ','TX1','TX2','Nghỉ','GPA','Thi','Tổng','Chữ','Δ thi','Δ tổng','d','Δ TX1','Δ TX2','Δ nghỉ','Δ GPA'],
                           [100,142,48,48,48,55,52,75,45,60,80,70,65,65,65,65])

    def du_lieu(self):
        t=self.trang('Dữ liệu')
        d=dong(t)
        nut(d,'Mở CSV',self.mo)
        nut(d,'Mẫu + điểm thật',lambda:self.mo(MAU))
        nut(d,'Chỉ điểm thật',lambda:self.mo(TEP))
        ttk.Label(d,text='   Tìm mã, môn, học kỳ').pack(side='left')
        self.tim=ttk.Entry(d,width=22)
        self.tim.pack(side='left',padx=5)
        self.tim.bind('<KeyRelease>',self.loc_bang)
        self.dem=nhan(t)
        self.bang_ds=bang(t,['Mã SV','Học phần','Kỳ học','TX1','TX2','Nghỉ','GPA','Thi','Tổng','Chữ / Điều kiện','Nguồn'],
                          [110,160,148,55,55,55,60,55,75,128,110])

    def loc_bang(self,event=None):
        q=self.tim.get().strip().casefold()
        ds=[s for s in self.ds if q in f'{s.ma} {s.mon} {s.ky_hoc}'.casefold()]
        self.dem.config(text=f'{len(ds)} hồ sơ hiển thị. Bộ lọc này không thay đổi mẫu dùng cho KNN.')
        hien(self.bang_ds,[(s.ma,s.mon,s.ky_hoc,s.a,s.b,s.nghi,s.gpa,s.thi if s.thi is not None else '—',
                           f'{s.tong:.4f}' if s.tong is not None else '—',s.chu,'Người dùng' if s.nguoi_dung else 'Mẫu' if self.tep==MAU else 'CSV nhập') for s in ds])

    def mo(self,tep=None):
        if not tep:
            tep=filedialog.askopenfilename(filetypes=[('CSV','*.csv')])
        if tep:
            try:
                self.ds=ket_hop(tep)
            except (OSError,ValueError,csv.Error) as e:
                messagebox.showerror('CSV không hợp lệ',str(e))
                return
            self.tep=Path(tep)
            self.cap_nhat()

    def tieu_de(self):
        ten='Mẫu' if self.tep==MAU else self.tep.name
        n=sum(s.nguoi_dung for s in self.ds)
        self.head.config(text=f'KNN   /   Điểm học phần     •     {ten}     •     {len(self.ds)} hồ sơ, {n} do người dùng nhập')

    def cap_nhat(self):
        self.tieu_de()
        self.thu.delete(0,'end')
        self.mon.config(values=list(dict.fromkeys(s.mon for s in self.ds)))
        self.mon.current(0)
        self.tim.delete(0,'end')
        self.loc_bang()
        self.info.config(text='Cấu hình lấy từ thẻ Dự đoán. Chọn K bằng kỳ áp chót, kiểm tra trên kỳ gần nhất.')
        for b in (self.cv,self.sai,self.mt,self.moc,self.bang_gan):
            hien(b,[])
        self.dung.config(state='disabled')
        self.td.config(text='Bấm Dự đoán và lưu để tính.')
        for l in (self.thong_tin,self.mo_ta,self.so):
            l.config(text='')
        self.tinh(False)

    def nguoi_moi(self):
        for o in (self.ma,self.thu):
            o.delete(0,'end')
        for key in ['TX1','TX2','Số tiết nghỉ','GPA hệ 4']:
            self.f[key].set('')
        self.td.config(text='Nhập thông tin của người tiếp theo')
        for label in [self.kq_thu,self.thong_tin,self.mo_ta,self.so]:
            label.config(text='')
        for b in (self.moc,self.bang_gan):
            hien(b,[])

    def dau_vao(self,lay_thi=False):
        v=[o.get() for o in self.f.values()]
        v[1]=nam_hoc(v[1])
        ma=ma_an_danh(self.ma.get())
        x=tao(*v[:7],thi=self.thu.get() if lay_thi else '',ma=ma)
        return x,so_nguyen(v[7],'K',1),v[8],v[9],self.gan_ky.get()

    def nap_lai(self):
        ds=ket_hop(self.tep)
        if ds!=self.ds:
            self.ds=ds
            self.tieu_de()
            self.loc_bang()
            self.dung.config(state='disabled')
            self.info.config(text='Dữ liệu đã thay đổi. Bấm Đánh giá theo thời gian để tính lại.')
            for b in (self.cv,self.sai,self.mt):
                hien(b,[])

    def tinh(self,luu=True):
        try:
            x,k,c,w,g=self.dau_vao(luu)
            self.nap_lai()
            r=du_doan(self.ds,x,k,c,w,g)
        except (ValueError,OSError,csv.Error) as e:
            messagebox.showerror('Kiểm tra dữ liệu',str(e))
            return
        cau=f"{x.mon} · {x.ky_hoc} · TX {x.a} và {x.b} · Nghỉ {x.nghi} · GPA {x.gpa}"
        cfg=f"K={k} · {c} · {w} · "+('Kỳ gần nhất' if g else 'Kỳ trước và điểm thật cùng kỳ')
        a,b=tom_tat(x,r)
        self.td.config(text=a)
        self.thong_tin.config(text=b)
        self.mo_ta.config(text='Lần tính gần nhất: '+cau+'\n'+cfg)
        self.so.config(text=cau+'\n'+(cfg if r['gan'] else r['thong_bao']))
        self.kq_thu.config(text='Để trống mã để tự tạo. Nhập lại mã cũ để loại hồ sơ của mình.')
        if luu and x.thi is not None:
            self.ma.delete(0,'end')
            self.ma.insert(0,x.ma)
            try:
                msg=luu_diem(x)
                self.nap_lai()
                if x.tong is not None:
                    msg+=f' Tổng thực tế {x.tong:.4f} ({x.chu}).'
                    if r['thi'] is not None:
                        msg+=f" Thi thật − dự đoán: {x.thi-r['thi']:+.2f}."
                self.kq_thu.config(text=msg)
            except (ValueError,OSError,csv.Error) as e:
                self.kq_thu.config(text='Không ghi thêm điểm thi.')
                messagebox.showerror('Kiểm tra CSV',str(e))

        hien(self.moc,bang_moc(x,r))
        hien(self.bang_gan,so_sanh(x,r))
        if luu and r['gan']:
            try:
                lich_su.luu(x,r,cfg+' · '+self.tep.name)
                self.tai_lich()
            except sqlite3.Error as e:
                messagebox.showwarning('Chưa lưu được',str(e))

    def kiem_tra(self):
        t=self.trang('Đánh giá')
        d=dong(t)
        self.chay=nut(d,'Đánh giá theo thời gian',self.danh_gia,True)
        self.dung=nut(d,'Áp dụng K',self.ap_dung)
        nut(d,'Xuất kết quả CSV',lambda:xuat(self.sai))
        self.info=nhan(t)
        self.info.configure(wraplength=860)
        h=dong(t)
        l=ttk.Frame(h)
        l.pack(side='left',padx=(0,12))
        self.cv=bang(l,['K','MAE kiểm định'],[50,124],5)
        self.mt=bang(h,['Thật / Đoán']+CHU,[115]+[53]*8,8)
        nhan(t,'Ma trận điểm chữ theo hàng thực tế, cột dự đoán. Bảng dưới xếp theo sai số thi giảm dần.')
        self.sai=bang(t,['Mã','Thi thật','Thi đoán','Sai số thi','Tổng thật','Tổng đoán','Chữ thật','Chữ đoán'],[106,78,99,99,100,115,95,100],4)

    def danh_gia(self):
        try:
            x,_,c,w,g=self.dau_vao()
            self.nap_lai()
        except (ValueError,OSError,csv.Error) as e:
            messagebox.showerror('Cấu hình',str(e))
            return
        ds=self.ds
        self.chay.config(state='disabled')
        self.dung.config(state='disabled')
        self.info.config(text='Đang đánh giá…')
        for b in (self.cv,self.sai,self.mt):
            hien(b,[])
        job=self.pool.submit(danh_gia,ds,x,c,w,g)

        def nhan_kq():
            if not job.done():
                self.root.after(80,nhan_kq)
                return
            self.chay.config(state='normal')
            if ds is not self.ds:
                return
            if job.exception():
                self.info.config(text=str(job.exception()))
                return
            r=job.result()
            self.lan=(x,c,w,g,r['k'])
            self.dung.config(state='normal')
            self.info.config(text=f"{x.mon} · {c} · {w} · Chọn K = {r['k']} trên {r['chon']} · Kiểm tra {r['thu']}\n"
                             f"MAE thi {r['mae']:.3f}   ·   RMSE {r['rmse']:.3f}   ·   Đúng điểm chữ {r['dung']}/{r['n']}   ·   Đúng qua/trượt {r['dat']}/{r['n']}")
            hien(self.cv,[(k,f'{v:.4f}') for k,v in r['cv'].items()])
            hien(self.mt,[(chu,*row) for chu,row in zip(CHU,r['mt'])])
            hien(self.sai,[(ma,a,f'{b:.3f}',f'{err:.3f}',f'{t:.4f}',f'{u:.4f}',v,z) for ma,a,b,err,t,u,v,z in r['chi_tiet']])
        nhan_kq()

    def ap_dung(self):
        x,c,w,g,k=self.lan
        for key,v in [('Học phần',x.mon),('Năm học',f'{x.nam}–{x.nam+1}'),('Học kỳ',x.ky),('K',k),('Độ đo',c),('Trọng số',w)]:
            self.f[key].set(v)
        self.gan_ky.set(g)
        self.thu.delete(0,'end')
        self.tab.select(0)
        self.tinh(False)

    def lich(self):
        t=self.trang('Lịch sử')
        nut(dong(t),'Xuất lịch sử CSV',lambda:xuat(self.ls))
        nhan(t,'Kết quả lưu cục bộ trong data/lich_su.db. Cột Cần thi là mức tối thiểu để qua môn.')
        self.ls=bang(t,['Lúc','Học phần','Học kỳ','TX1','TX2','Nghỉ','GPA','Cần thi','Thi đoán','Tổng','Chữ','Cấu hình'],
                     [146,165,142,52,52,50,52,80,90,84,48,480])
        self.tai_lich()

    def tai_lich(self):
        try:
            hien(self.ls,lich_su.doc())
        except sqlite3.Error as e:
            messagebox.showwarning('Lịch sử',str(e))
