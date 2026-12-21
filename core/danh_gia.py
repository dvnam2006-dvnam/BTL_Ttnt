"""Kiểm định theo thời gian: chỉ so sánh với các kỳ cũ hơn."""
from .knn import loc,tim,tinh_thi
from .quy_tac import diem_chu,tong_diem,CHU
from math import sqrt

CAC_K = [1,3,5,7,9]


def danh_gia(ds,x,cach='Euclidean',kieu='Đồng đều',gan_nhat=False):
    tap = loc(ds,x)
    cac_ky = sorted({s.thoi_gian for s in tap})
    if len(cac_ky)<3:
        raise ValueError('Cần ít nhất ba kỳ đã có điểm thi trước kỳ dự đoán.')
    hoc = [s for s in tap if s.thoi_gian < cac_ky[-2]]
    chon = [s for s in tap if s.thoi_gian == cac_ky[-2]]
    thu = [s for s in tap if s.thoi_gian == cac_ky[-1]]
    # Chỉ dùng kỳ áp chót để chọn K. Kỳ gần nhất dành riêng để kiểm tra.
    bang = [(s,tim(loc(hoc,s,gan_nhat),s,max(CAC_K),cach)) for s in chon]
    ds_thu = [(s,tim(loc(hoc+chon,s,gan_nhat),s,max(CAC_K),cach)) for s in thu]
    gioi_han = min(len(g) for s,g in bang+ds_thu)
    cv = {}
    for k in CAC_K:
        if k <= gioi_han:
            cv[k] = sum(abs(float(tinh_thi(g[:k],kieu)-s.thi)) for s,g in bang)/len(chon)
    if not cv:
        raise ValueError('Không đủ hồ sơ khác sinh viên để đánh giá.')
    k = min(cv,key=cv.get)
    chi_tiet = []
    mt = [[0]*len(CHU) for _ in CHU]
    for s,g in ds_thu:
        thi = tinh_thi(g[:k],kieu)
        tong = tong_diem(s.a,s.b,thi)
        chu = diem_chu(tong)
        mt[CHU.index(s.chu)][CHU.index(chu)] += 1
        chi_tiet.append((s.ma,s.thi,thi,abs(s.thi-thi),s.tong,tong,s.chu,chu))
    n = len(thu)
    return dict(k=k,cv=cv,chon=chon[0].ky_hoc,thu=thu[0].ky_hoc,n=n,n_chon=len(chon),n_hoc=len(hoc),
                mae=sum(float(r[3]) for r in chi_tiet)/n,
                rmse=sqrt(sum(float(r[3])**2 for r in chi_tiet)/n),
                dung=sum(r[-1]==r[-2] for r in chi_tiet),
                dat=sum((r[-1]=='F')==(r[-2]=='F') for r in chi_tiet),
                mt=mt,chi_tiet=sorted(chi_tiet,key=lambda r:-r[3]))
