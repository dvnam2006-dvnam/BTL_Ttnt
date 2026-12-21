"""Quy ước bài tập, không phải bảng điểm chính thức của trường."""
from decimal import Decimal as D, InvalidOperation

LAY_CA_4 = True
NGHI_TOI_DA = 12
MOC = [('A','8.5'),('B+','8'),('B','7'),('C+','6.5'),('C','5.5'),('D+','5')]
CHU = [x for x, _ in MOC] + ['D', 'F']
DIEU_KIEN = '≥ 4' if LAY_CA_4 else '> 4'


def doc_so(s, ten, max_so=10):
    try:
        v = D(str(s).strip().replace(',', '.'))
    except InvalidOperation:
        raise ValueError(f'{ten} phải là số.') from None
    if not v.is_finite() or not 0 <= v <= max_so or v != v.quantize(D('.01')):
        raise ValueError(f'{ten} phải từ 0 đến {max_so}, tối đa hai số lẻ.')
    return v


def qua(tong):
    return tong >= 4 if LAY_CA_4 else tong > 4


def tong_diem(a, b, thi):
    return D('.15') * (a+b) + D('.70') * thi


def diem_chu(tong):
    if not qua(tong):
        return 'F'
    for chu, moc in MOC:
        if tong >= D(moc):
            return chu
    return 'D'


def muc_tieu(a, b, nghi):
    # Duyệt điểm thi theo bước 0,1. Điểm tổng giữ nguyên khi so với mốc.
    ket_qua = {c: None for c in CHU[:-1]}
    if nghi > NGHI_TOI_DA:
        return ket_qua
    for i in range(101):
        thi = D(i)/10
        tong = tong_diem(a,b,thi)
        for chu, moc in MOC:
            if ket_qua[chu] is None and tong >= D(moc):
                ket_qua[chu] = thi
        if ket_qua['D'] is None and qua(tong):
            ket_qua['D'] = thi
    return ket_qua
