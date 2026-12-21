from .quy_tac import MOC, DIEU_KIEN, NGHI_TOI_DA, tong_diem, diem_chu


def tom_tat(x,r):
    if x.nghi > NGHI_TOI_DA:
        return r['thong_bao'], 'Điểm thi không bù được điều kiện số tiết nghỉ.'
    can = r['moc']['D']
    goc = f'Cần thi ≥ {can:.1f} để qua môn  ·  Điểm quá trình đã quy đổi {tong_diem(x.a,x.b,0):.4f}'
    if not r['gan']:
        return goc,r['thong_bao']
    t = r['thi']
    dau = f"{r['thong_bao']}   ·   Thi {t:.2f}   ·   Tổng {r['tong']:.4f}   ·   {r['chu']}"
    phu = (f"{goc}\nSo với mốc thi cần đạt: {t-can:+.2f} điểm. "
           f"{r['dat']}/{len(r['gan'])} bạn tương tự đã qua (không phải xác suất cá nhân).\n"
           f"Nhóm cũ thi TB {r['tb_thi']:.2f}, tổng TB {r['tb_tong']:.3f}. "
           f"Tổng dự đoán của bạn trừ TB nhóm: {r['tong']-r['tb_tong']:+.3f}.")
    return dau,phu


def bang_moc(x,r):
    if x.nghi > NGHI_TOI_DA:
        return []
    rows = []
    for chu,moc in MOC+[('D','4')]:
        can = r['moc'][chu]
        khoang = '—'
        if can is not None and r['thi'] is not None:
            khoang = f"{r['thi']-can:+.2f}"
        rows.append((chu, '≥ '+moc if chu!='D' else DIEU_KIEN,
                     'Không thể' if can is None else f'{can:.1f}',khoang))
    return rows


def so_sanh(x,r):
    rows=[]
    for d,s in r['gan']:
        rows.append((s.ma,s.ky_hoc,s.a,s.b,s.nghi,s.gpa,s.thi,f'{s.tong:.4f}',s.chu,
                     f"{r['thi']-s.thi:+.2f}",f"{r['tong']-s.tong:+.4f}",f'{d:.4f}',
                     f'{x.a-s.a:+.2f}',f'{x.b-s.b:+.2f}',f'{x.nghi-s.nghi:+d}',f'{x.gpa-s.gpa:+.2f}'))
    return rows
