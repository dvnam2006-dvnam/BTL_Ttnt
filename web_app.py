"""Web demo cục bộ cho KNN dự đoán điểm học phần (chỉ dùng thư viện chuẩn)."""
from __future__ import annotations

import csv
import json
import mimetypes
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from core import lich_su
from core.danh_gia import danh_gia
from core.dong_gop import TEP, ket_hop, luu_diem, ma_an_danh, nam_hoc
from core.du_lieu import MAU, so_nguyen, tao
from core.knn import CACH, KIEU, du_doan
from core.quy_tac import CHU, NGHI_TOI_DA
from core.trinh_bay import bang_moc, so_sanh, tom_tat

GOC = Path(__file__).resolve().parent
WEB_DIR = GOC / 'web'
HOST = '127.0.0.1'
PORT = 8765


def _nguon_path(nguon: str) -> Path:
    if nguon == 'chi_diem_that':
        return TEP
    return MAU


def _da_luu_lich_su(x, r, cau_hinh: str) -> bool:
    rows = lich_su.truy_van(
        '''SELECT 1 FROM lich_su
           WHERE mon=? AND ky=? AND tx1=? AND tx2=? AND nghi=? AND gpa=?
             AND can=? AND thi=? AND tong=? AND chu=? AND cau_hinh=?
           LIMIT 1''',
        (
            x.mon,
            x.ky_hoc,
            str(x.a),
            str(x.b),
            x.nghi,
            str(x.gpa),
            str(r['moc']['D']),
            f"{r['thi']:.3f}",
            f"{r['tong']:.4f}",
            r['chu'],
            cau_hinh,
        ),
    )
    return bool(rows)


def _xay_du_bao_payload(body: dict) -> dict:
    nguon = body.get('nguon', 'mau')
    ds = ket_hop(_nguon_path(nguon))
    mon = str(body.get('hoc_phan', '')).strip()
    nam = nam_hoc(body.get('nam_hoc', '2026–2027'))
    ky = body.get('hoc_ky', '1')
    tx1 = body.get('tx1', '')
    tx2 = body.get('tx2', '')
    nghi = body.get('so_tiet_nghi', '')
    gpa = body.get('gpa', '')
    k = so_nguyen(body.get('k', 5), 'K', 1)
    cach = body.get('do_do', CACH[0])
    kieu = body.get('trong_so', KIEU[0])
    gan_nhat = bool(body.get('chi_ky_gan_nhat', False))
    luu = bool(body.get('luu', False))
    diem_thi = body.get('diem_thi', '') if luu else ''
    ma = ma_an_danh(str(body.get('ma_an_danh', '')))

    x = tao(mon, nam, ky, tx1, tx2, nghi, gpa, diem_thi, ma)
    r = du_doan(ds, x, k, cach, kieu, gan_nhat)
    dau, phu = tom_tat(x, r)

    cau = f"{x.mon} · {x.ky_hoc} · TX {x.a} và {x.b} · Nghỉ {x.nghi} · GPA {x.gpa}"
    cfg = f"K={k} · {cach} · {kieu} · " + ('Kỳ gần nhất' if gan_nhat else 'Kỳ trước và điểm thật cùng kỳ')

    ket_qua_luu = ''
    canh_bao_luu = ''
    da_luu_trung = False
    if luu and x.thi is not None:
        try:
            msg = luu_diem(x)
            if msg.startswith('Đã có kết quả này'):
                da_luu_trung = True
                msg = 'Dữ liệu này đã được lưu. Không ghi trùng.'
            if x.tong is not None:
                msg += f' Tổng thực tế {x.tong:.4f} ({x.chu}).'
                if r['thi'] is not None:
                    msg += f" Thi thật − dự đoán: {x.thi - r['thi']:+.2f}."
            ket_qua_luu = msg
            ds = ket_hop(_nguon_path(nguon))
        except (ValueError, OSError, csv.Error) as e:
            canh_bao_luu = str(e)

    if luu and r['gan']:
        try:
            ten_tep = 'nguoi_dung.csv' if nguon == 'chi_diem_that' else 'khoa_truoc.csv'
            cau_hinh_luu = cfg + ' · ' + ten_tep
            if _da_luu_lich_su(x, r, cau_hinh_luu):
                if x.thi is None:
                    da_luu_trung = True
                    ket_qua_luu = 'Dữ liệu này đã được lưu.'
            else:
                lich_su.luu(x, r, cau_hinh_luu)
                if x.thi is None and not ket_qua_luu:
                    ket_qua_luu = 'Đã lưu kết quả dự đoán vào lịch sử.'
        except sqlite3.Error as e:
            canh_bao_luu = (canh_bao_luu + ' ' if canh_bao_luu else '') + str(e)
    elif luu and not r['gan'] and not canh_bao_luu:
        if x.thi is None:
            da_luu_trung = True
            ket_qua_luu = f"Chưa lưu vào lịch sử vì chưa đủ dữ liệu dự đoán: {r['thong_bao']}"
        elif ket_qua_luu:
            ket_qua_luu += f" (Chưa lưu lịch sử dự đoán: {r['thong_bao']})"

    moc_rows = [[str(c) for c in row] for row in bang_moc(x, r)]
    gan_rows = [[str(c) for c in row] for row in so_sanh(x, r)]

    return {
        'ok': True,
        'ma_an_danh': x.ma,
        'dau': dau,
        'phu': phu,
        'cau': cau,
        'cau_hinh': cfg,
        'thong_bao': r['thong_bao'],
        'du_dk': x.nghi <= NGHI_TOI_DA,
        'co_ket_qua': bool(r['gan']),
        'thi_du_doan': f"{r['thi']:.2f}" if r['thi'] is not None else None,
        'tong_du_doan': f"{r['tong']:.4f}" if r['tong'] is not None else None,
        'chu_du_doan': r.get('chu'),
        'can_thi_qua': f"{r['moc']['D']:.1f}" if r['moc']['D'] is not None else None,
        'moc': moc_rows,
        'gan': gan_rows,
        'ket_qua_luu': ket_qua_luu,
        'canh_bao_luu': canh_bao_luu,
        'da_luu_trung': da_luu_trung,
        'tong_ho_so': len(ds),
        'so_nguoi_dung': sum(s.nguoi_dung for s in ds),
    }


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        pass

    def _send_json(self, data: dict, status: int = 200) -> None:
        raw = json.dumps(data, ensure_ascii=False).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(raw)

    def _read_json(self) -> dict:
        length = int(self.headers.get('Content-Length', '0'))
        if length == 0:
            return {}
        return json.loads(self.rfile.read(length).decode('utf-8'))

    def do_GET(self) -> None:
        parsed = urlparse(self.path)
        path = parsed.path
        qs = parse_qs(parsed.query)

        if path == '/api/health':
            return self._send_json({'ok': True, 'status': 'ready'})

        if path == '/api/meta':
            try:
                nguon = qs.get('nguon', ['mau'])[0]
                ds = ket_hop(_nguon_path(nguon))
                mon = list(dict.fromkeys(s.mon for s in ds))
                return self._send_json({
                    'ok': True,
                    'nguon': nguon,
                    'hoc_phan': mon,
                    'do_do': CACH,
                    'trong_so': KIEU,
                    'chu': CHU,
                    'tong_ho_so': len(ds),
                    'so_nguoi_dung': sum(s.nguoi_dung for s in ds),
                })
            except (ValueError, OSError, csv.Error) as e:
                return self._send_json({'ok': False, 'error': str(e)}, status=400)

        if path == '/api/du-lieu':
            try:
                nguon = qs.get('nguon', ['mau'])[0]
                q = qs.get('q', [''])[0].strip().casefold()
                ds = ket_hop(_nguon_path(nguon))
                loc_ds = [s for s in ds if q in f'{s.ma} {s.mon} {s.ky_hoc}'.casefold()]
                rows = [
                    [
                        s.ma,
                        s.mon,
                        s.ky_hoc,
                        str(s.a),
                        str(s.b),
                        str(s.nghi),
                        str(s.gpa),
                        str(s.thi) if s.thi is not None else '—',
                        f'{s.tong:.4f}' if s.tong is not None else '—',
                        s.chu,
                        'Người dùng' if s.nguoi_dung else 'Mẫu',
                    ]
                    for s in loc_ds
                ]
                return self._send_json({
                    'ok': True,
                    'tong_goc': len(ds),
                    'so_nguoi_dung': sum(s.nguoi_dung for s in ds),
                    'so_hien_thi': len(rows),
                    'rows': rows,
                })
            except (ValueError, OSError, csv.Error) as e:
                return self._send_json({'ok': False, 'error': str(e)}, status=400)

        if path == '/api/lich-su':
            try:
                rows = [[str(c) for c in row] for row in lich_su.doc()]
                return self._send_json({'ok': True, 'rows': rows})
            except sqlite3.Error as e:
                return self._send_json({'ok': False, 'error': str(e)}, status=500)

        # Static files
        if path == '/' or path == '/index.html':
            target = WEB_DIR / 'index.html'
        else:
            rel = path.lstrip('/')
            target = (WEB_DIR / rel).resolve()
            if not str(target).startswith(str(WEB_DIR.resolve())) or not target.is_file():
                self.send_response(404)
                self.end_headers()
                self.wfile.write(b'Not Found')
                return

        content = target.read_bytes()
        mime, _ = mimetypes.guess_type(str(target))
        self.send_response(200)
        self.send_header('Content-Type', (mime or 'text/html') + '; charset=utf-8')
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def do_POST(self) -> None:
        parsed = urlparse(self.path)
        try:
            body = self._read_json()
        except json.JSONDecodeError:
            return self._send_json({'ok': False, 'error': 'Dữ liệu JSON không hợp lệ.'}, status=400)

        if parsed.path == '/api/du-doan':
            try:
                return self._send_json(_xay_du_bao_payload(body))
            except (ValueError, OSError, csv.Error) as e:
                return self._send_json({'ok': False, 'error': str(e)}, status=400)

        if parsed.path == '/api/danh-gia':
            try:
                nguon = body.get('nguon', 'mau')
                ds = ket_hop(_nguon_path(nguon))
                mon = str(body.get('hoc_phan', '')).strip()
                nam = nam_hoc(body.get('nam_hoc', '2026–2027'))
                ky = body.get('hoc_ky', '1')
                tx1 = body.get('tx1', '7')
                tx2 = body.get('tx2', '8')
                nghi = body.get('so_tiet_nghi', '4')
                gpa = body.get('gpa', '3.0')
                cach = body.get('do_do', CACH[0])
                kieu = body.get('trong_so', KIEU[0])
                gan_nhat = bool(body.get('chi_ky_gan_nhat', False))
                ma = ma_an_danh(str(body.get('ma_an_danh', '')))
                x = tao(mon, nam, ky, tx1, tx2, nghi, gpa, '', ma)
                r = danh_gia(ds, x, cach, kieu, gan_nhat)
                return self._send_json({
                    'ok': True,
                    'mon': x.mon,
                    'nam_hoc': f'{x.nam}–{x.nam + 1}',
                    'hoc_ky': str(x.ky),
                    'do_do': cach,
                    'trong_so': kieu,
                    'chi_ky_gan_nhat': gan_nhat,
                    'k': r['k'],
                    'chon': r['chon'],
                    'thu': r['thu'],
                    'n': r['n'],
                    'n_chon': r['n_chon'],
                    'n_hoc': r['n_hoc'],
                    'mae': round(r['mae'], 3),
                    'rmse': round(r['rmse'], 3),
                    'dung': r['dung'],
                    'dat': r['dat'],
                    'chu': CHU,
                    'cv': [[k, f'{v:.4f}'] for k, v in r['cv'].items()],
                    'mt': [[chu, *row] for chu, row in zip(CHU, r['mt'])],
                    'chi_tiet': [
                        [ma, str(a), f'{b:.3f}', f'{err:.3f}', f'{t:.4f}', f'{u:.4f}', v, z]
                        for ma, a, b, err, t, u, v, z in r['chi_tiet']
                    ],
                })
            except (ValueError, OSError, csv.Error) as e:
                return self._send_json({'ok': False, 'error': str(e)}, status=400)

        self.send_response(404)
        self.end_headers()


def main() -> None:
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f'KNN Web Demo dang chay tai http://{HOST}:{PORT}')
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
