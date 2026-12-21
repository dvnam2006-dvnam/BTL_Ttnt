"""Lưu điểm thực tế riêng với lịch sử dự đoán và dữ liệu mô phỏng."""
import csv
import os
import re
from pathlib import Path
from tempfile import NamedTemporaryFile
from uuid import uuid4
from .du_lieu import doc, GOC, MAU, so_nguyen
from .quy_tac import NGHI_TOI_DA

TEP = GOC / 'data' / 'nguoi_dung.csv'
COT = ['ma_sv','hoc_phan','nam_bat_dau','hoc_ky','tx1','tx2','tiet_nghi','gpa','diem_thi','diem_hoc_phan','diem_chu']


def nam_hoc(chuoi):
    """Nhận năm hoặc cả niên khóa, ví dụ 2026–2027."""
    p = str(chuoi).replace('–','-').split('-')
    n = so_nguyen(p[0], 'Năm học', 1900, 2200)
    if len(p)>2 or len(p)==2 and p[1].strip()!=str(n+1):
        raise ValueError('Năm học phải gồm hai năm liên tiếp, ví dụ 2026–2027.')
    return n


def ma_an_danh(ma):
    ma = ma.strip().upper()
    if not ma:
        return 'ND-'+uuid4().hex[:10].upper()
    if not re.fullmatch('[A-Z0-9][A-Z0-9_-]{0,31}',ma):
        raise ValueError('Mã ẩn danh chỉ dùng chữ A-Z, số, gạch ngang hoặc gạch dưới.')
    return ma


def khoa(s):
    return s.ma.casefold(),s.mon,s.thoi_gian


def doc_them():
    if not TEP.exists():
        return []
    ds=doc(TEP,cho_phep_rong=True)
    for s in ds:
        s.nguoi_dung=True
    return ds


def ket_hop(tep=MAU):
    them=doc_them()
    if Path(tep).resolve()==TEP.resolve():
        if not them:
            raise ValueError('Chưa có điểm thi thực tế nào được lưu.')
        return them
    goc=doc(tep)
    keys={khoa(s) for s in them}
    return [s for s in goc if khoa(s) not in keys]+them


def luu_diem(x):
    if x.thi is None:
        return 'Chưa có điểm thi. Không thêm vào CSV.'
    if x.nghi>NGHI_TOI_DA:
        return 'Không đủ điều kiện. Không thêm vào CSV.'
    if x.ma=='Mới' or ma_an_danh(x.ma)!=x.ma:
        raise ValueError('Cần dùng mã ẩn danh hợp lệ.')
    if x.mon.lstrip().startswith(('=','+','-','@')):
        raise ValueError('Tên học phần không hợp lệ.')
    # Khóa ghi khi mở nhiều cửa sổ. Thay tệp sau khi đã ghi đủ các dòng.
    lock=TEP.with_suffix('.lock')
    try:
        fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY)
    except FileExistsError:
        raise ValueError('CSV đang được ghi, hãy thử lại.') from None
    tmp=None
    try:
        os.close(fd)
        ds=doc_them()
        for s in ds:
            if khoa(s)==khoa(x):
                if (s.a,s.b,s.nghi,s.gpa,s.thi)==(x.a,x.b,x.nghi,x.gpa,x.thi):
                    return 'Đã có kết quả này. Không ghi trùng.'
                raise ValueError('Mã này đã có điểm khác cho môn và kỳ đã chọn. Dữ liệu cũ được giữ nguyên.')
        with NamedTemporaryFile('w',dir=TEP.parent,encoding='utf-8-sig',newline='',delete=False) as f:
            tmp=Path(f.name)
            w=csv.writer(f)
            w.writerow(COT)
            for s in ds+[x]:
                w.writerow([s.ma,s.mon,s.nam,s.ky,s.a,s.b,s.nghi,s.gpa,s.thi,s.tong,s.chu])
        os.replace(tmp,TEP)
        return 'Đã lưu điểm thật vào data/nguoi_dung.csv.'
    finally:
        if tmp is not None:
            tmp.unlink(missing_ok=True)
        lock.unlink(missing_ok=True)
