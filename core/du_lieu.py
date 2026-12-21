from dataclasses import dataclass
from pathlib import Path
import csv
from decimal import Decimal
from .quy_tac import doc_so, NGHI_TOI_DA, tong_diem, diem_chu

GOC = Path(__file__).resolve().parents[1]
MAU = GOC / 'data' / 'khoa_truoc.csv'


@dataclass
class HoSo:
    ma: str
    mon: str
    nam: int
    ky: int
    a: Decimal
    b: Decimal
    nghi: int
    gpa: Decimal
    thi: Decimal | None
    nguoi_dung: bool = False

    @property
    def thoi_gian(self):
        return self.nam, self.ky

    @property
    def ky_hoc(self):
        return f'HK{self.ky} {self.nam}–{self.nam+1}'

    @property
    def tong(self):
        return tong_diem(self.a,self.b,self.thi) if self.thi is not None and self.nghi<=NGHI_TOI_DA else None

    @property
    def chu(self):
        return diem_chu(self.tong) if self.tong is not None else 'Không đủ ĐK' if self.nghi>NGHI_TOI_DA else 'Chưa thi'


def so_nguyen(s, ten, nho=0, lon=9999):
    try:
        n = int(str(s).strip())
    except ValueError:
        raise ValueError(f'{ten} phải là số nguyên.') from None
    if not nho <= n <= lon:
        raise ValueError(f'{ten} phải từ {nho} đến {lon}.')
    return n


def tao(mon, nam, ky, a, b, nghi, gpa='', thi='', ma='Mới'):
    if not mon or not mon.strip() or not ma or not ma.strip():
        raise ValueError('Cần có mã sinh viên và tên học phần.')
    return HoSo(ma.strip(),mon.strip(),so_nguyen(nam,'Năm',1900,2200),so_nguyen(ky,'Học kỳ',1,3),
                doc_so(a,'TX1'),doc_so(b,'TX2'),so_nguyen(nghi,'Số tiết nghỉ'),
                doc_so(gpa,'GPA',4),
                doc_so(thi,'Điểm thi') if str(thi or '').strip() or thi==0 else None)


def doc(tep=MAU, cho_phep_rong=False):
    ds, ma_da_doc = [], set()
    with open(tep,encoding='utf-8-sig',newline='') as f:
        rdr = csv.DictReader(f, strict=True)
        cot = ['ma_sv','hoc_phan','nam_bat_dau','hoc_ky','tx1','tx2','tiet_nghi','gpa','diem_thi']
        for c in cot:
            if c not in (rdr.fieldnames or []):
                raise ValueError('Thiếu cột '+c)
        for row in rdr:
            try:
                sv = tao(row['hoc_phan'],row['nam_bat_dau'],row['hoc_ky'],row['tx1'],row['tx2'],
                         row['tiet_nghi'],row.get('gpa',''),row['diem_thi'],row['ma_sv'])
                key = (sv.ma.casefold(),sv.mon,sv.thoi_gian)
                if key in ma_da_doc:
                    raise ValueError('Trùng mã sinh viên trong cùng môn và kỳ.')
                ma_da_doc.add(key)
                ds.append(sv)
            except ValueError as loi:
                raise ValueError(f'Dòng {rdr.line_num}: {loi}') from None
    if not ds and not cho_phep_rong:
        raise ValueError('Tệp không có dữ liệu.')
    return ds
