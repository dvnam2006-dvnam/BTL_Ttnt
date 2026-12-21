import csv
from core.dong_gop import ket_hop, nam_hoc, ma_an_danh, luu_diem
from core.du_lieu import doc, tao, so_nguyen
from core.knn import du_doan
from core.trinh_bay import tom_tat, bang_moc, so_sanh
from core.danh_gia import danh_gia


def main():
    ds = ket_hop()
    mon = list(dict.fromkeys(s.mon for s in ds))
    print('DỰ ĐOÁN HỌC PHẦN | Dữ liệu mẫu và điểm người dùng')
    while True:
        try:
            chon = input('\n1. Ví dụ   2. Nhập thông tin   3. Đánh giá TTNT   0. Thoát\nChọn: ')
            if chon == '0':
                break
            ds = ket_hop()
            x = tao(mon[0],2026,1,7,8,4,3)
            k = 5
            if chon == '2':
                for i,m in enumerate(mon,1):
                    print(i,m)
                m = mon[so_nguyen(input('Số thứ tự môn: '),'Môn',1,len(mon))-1]
                x = tao(m,nam_hoc(input('Năm học (Enter 2026–2027): ') or '2026'),input('HK (Enter 1): ') or '1',
                        input('TX1: '),input('TX2: '),input('Số tiết nghỉ: '),input('GPA hệ 4: '),
                        input('Điểm thi của bạn (điểm thật sẽ lưu vào CSV, chưa thi để trống): '),
                        ma_an_danh(input('Mã ẩn danh (Enter tự tạo): ')))
                k = so_nguyen(input('K (Enter 5): ') or '5','K',1)
            elif chon == '3':
                r = danh_gia(ds,x)
                print('K và MAE kiểm định:',r['cv'])
                print(f"K = {r['k']}, MAE thi = {r['mae']:.3f}, đúng điểm chữ {r['dung']}/{r['n']}, đúng qua/trượt {r['dat']}/{r['n']}")
                continue
            elif chon != '1':
                continue
            r = du_doan(ds,x,k)
            print(x.mon,x.ky_hoc,'| TX1, TX2, nghỉ, GPA:',x.a,x.b,x.nghi,x.gpa)
            print(*tom_tat(x,r),sep='\n')
            if x.thi is not None:
                print(x.ma,luu_diem(x))
                if x.tong is not None:
                    print(f'Tổng thật {x.tong:.4f} ({x.chu})')
            if r['moc']['D'] is not None:
                print('Mục tiêu | Tổng | Thi cần đạt | Dự đoán trừ mốc')
                for row in bang_moc(x,r):
                    print(*row,sep=' | ')
                print('F khi tổng dưới 4.')
            if r['gan']:
                print('Mã | Kỳ | TX1 | TX2 | Nghỉ | GPA | Thi | Tổng | Chữ | Δ thi | Δ tổng | d')
                for row in so_sanh(x,r):
                    print(*row[:12],sep=' | ')
        except (ValueError,OSError,csv.Error) as loi:
            print(loi)


if __name__ == '__main__':
    main()
