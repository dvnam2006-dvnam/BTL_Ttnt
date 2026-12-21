"""Dự đoán điểm thi, không lấy điểm thi làm đặc trưng tìm láng giềng."""
from decimal import Decimal as D
from math import sqrt
from .quy_tac import NGHI_TOI_DA, tong_diem, diem_chu, muc_tieu

CACH = ['Euclidean', 'Manhattan']
KIEU = ['Đồng đều', 'Theo khoảng cách']


def khoang_cach(x,y,cach):
    hieu = [float((x.a-y.a)/10), float((x.b-y.b)/10),
            (x.nghi-y.nghi)/NGHI_TOI_DA, float((x.gpa-y.gpa)/4)]
    if cach == 'Manhattan':
        return sum(abs(h) for h in hieu)
    if cach != 'Euclidean':
        raise ValueError('Độ đo không hợp lệ.')
    return sqrt(sum(h*h for h in hieu))


def loc(ds,x,gan_nhat=False,cung_ky=False):
    tap = [s for s in ds if s.mon == x.mon and (s.thoi_gian < x.thoi_gian
           or (cung_ky and s.nguoi_dung and s.thoi_gian == x.thoi_gian))
           and s.nghi <= NGHI_TOI_DA and s.thi is not None and s.ma.casefold()!=x.ma.casefold()]
    if tap and gan_nhat:
        ky = max(s.thoi_gian for s in tap)
        tap = [s for s in tap if s.thoi_gian == ky]
    return tap


def tim(tap,x,k,cach):
    ds = [(khoang_cach(x,s,cach),s) for s in tap]
    ds.sort(key=lambda cap:(cap[0],cap[1].ma,cap[1].thoi_gian))
    return ds[:k]


def tinh_thi(gan,kieu):
    if kieu == 'Đồng đều':
        w = [D(1) for _ in gan]
    elif kieu == 'Theo khoảng cách':
        if any(d==0 for d,s in gan):
            w = [D(int(d==0)) for d,s in gan]
        else:
            w = [D(1)/D(str(d)) for d,s in gan]
    else:
        raise ValueError('Trọng số không hợp lệ.')
    return sum(t*s.thi for t,(_,s) in zip(w,gan))/sum(w)


def du_doan(ds,x,k=5,cach='Euclidean',kieu='Đồng đều',gan_nhat=False):
    if k < 1:
        raise ValueError('K phải lớn hơn 0.')
    r = dict(moc=muc_tieu(x.a,x.b,x.nghi),gan=[],thi=None,tong=None)
    if x.nghi > NGHI_TOI_DA:
        return dict(r,thong_bao='Không đủ điều kiện qua môn vì nghỉ quá 12 tiết.')
    tap = loc(ds,x,gan_nhat,cung_ky=not gan_nhat)
    if len(tap)<k:
        return dict(r,thong_bao=f'Có {len(tap)} hồ sơ hợp lệ, cần {k}. Hãy giảm K hoặc bổ sung dữ liệu.')
    gan = tim(tap,x,k,cach)
    thi = tinh_thi(gan,kieu)
    tong = tong_diem(x.a,x.b,thi)
    chu = diem_chu(tong)
    return dict(r,gan=gan,thi=thi,tong=tong,chu=chu,
                dat=sum(s.chu!='F' for _,s in gan),
                tb_thi=sum(s.thi for _,s in gan)/k,
                tb_tong=sum(s.tong for _,s in gan)/k,
                thong_bao='Dự đoán qua môn' if chu!='F' else 'Dự đoán chưa qua môn')
