"""Tạo bộ dữ liệu mô phỏng riêng, không ghi đè tệp người dùng đã nhập."""
from random import Random
from pathlib import Path
import csv

def tao():
    rng = Random(42)
    def diem(v):
        return round(max(0, min(10, v)), 1)
    tep = Path(__file__).parent / 'data' / 'khoa_truoc.csv'
    with tep.open('w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f)
        w.writerow(['ma_sv','hoc_phan','nam_bat_dau','hoc_ky','tx1','tx2','tiet_nghi','gpa','diem_thi'])
        for m, mon in enumerate(['Trí tuệ nhân tạo', 'Mạng máy tính', 'Hệ điều hành']):
            for nam, ky in [(2024,1),(2024,2),(2025,1),(2025,2)]:
                for i in range(1,76):
                    nang_luc = rng.uniform(2.3, 9.6)
                    a = diem(nang_luc + rng.gauss(.5,1))
                    b = diem(nang_luc + rng.gauss(.4,1))
                    nghi = max(0,round(rng.gauss(8-.55*nang_luc, 4)))
                    gpa = round(max(0,min(4,nang_luc*.34+rng.gauss(.35,.4))),2)
                    thi = '' if nghi>12 else diem(nang_luc+.3-.08*nghi-.2*m+rng.gauss(0,1.15))
                    w.writerow([f'SV{str(nam)[2:]}{ky}{m}{i:03d}',mon,nam,ky,a,b,nghi,gpa,thi])

if __name__ == '__main__':
    tao()
