from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from decimal import Decimal as D
from core.du_lieu import doc,tao
from core.quy_tac import muc_tieu,tong_diem,diem_chu,CHU
from core.knn import loc,du_doan,CACH,KIEU
from core.danh_gia import danh_gia
from core.trinh_bay import so_sanh,bang_moc,tom_tat
from core import lich_su

class TestHocPhan(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.ds=doc()
        cls.x=tao('Trí tuệ nhân tạo',2026,1,7,8,4,3)

    def test_bien_4(self):
        self.assertEqual(tong_diem(D(7),D(8),D('2.5')),4)
        self.assertEqual(diem_chu(D('4.00')),'D')
        self.assertEqual(diem_chu(D('3.9999')),'F')

    def test_moc(self):
        self.assertEqual([diem_chu(D(s)) for s in ['8.5','8','7','6.5','5.5','5','4','3.99']],CHU)

    def test_12_13(self):
        for n in (12,13):
            x=tao(self.x.mon,2026,1,10,10,n,4)
            r=du_doan(self.ds,x)
            self.assertEqual(r['thi'] is None,n==13)
            self.assertEqual(bool(bang_moc(x,r)),n==12)
            self.assertIn('12',tom_tat(x,r)[0]) if n==13 else None

    def test_muc_tieu(self):
        for a in [D(0),D('5.32'),D(10)]:
            for b in [D(0),D(8),D(10)]:
                for c,m in muc_tieu(a,b,0).items():
                    def dat(t):
                        return CHU.index(diem_chu(tong_diem(a,b,t)))<=CHU.index(c)
                    if m is None:
                        self.assertFalse(dat(D(10)))
                    else:
                        self.assertTrue(dat(m))
                        self.assertFalse(dat(m-D('.1')))

    def test_loc(self):
        m=self.x.mon
        ds=[tao(m,2026,1,7,8,4,3,10),tao('khác',2025,1,7,8,4,3,10),
            tao(m,2025,1,7,8,13,3,10),tao(m,2025,1,7,8,4,3,'','1'),
            tao(m,2024,2,7,8,4,3,5,'2'),tao(m,2025,1,7,8,4,3,8,'3')]
        self.assertEqual(loc(ds,self.x),ds[-2:])
        self.assertEqual(loc(ds,self.x,True),ds[-1:])

    def test_khong_du(self):
        r=du_doan([],self.x)
        self.assertIsNone(r['thi'])
        self.assertEqual(r['moc']['D'],D('2.5'))

    def test_vi_du(self):
        r=du_doan(self.ds,self.x)
        self.assertEqual((r['thi'],r['tong'],r['chu']),(D('7.02'),D('7.164'),'B'))
        self.assertEqual(so_sanh(self.x,r)[0][9],'-0.68')
        self.assertEqual(r['moc']['B+'],D('8.3'))

    def test_trung(self):
        ds=[tao(self.x.mon,2025,1,7,8,4,3,8,'S1')]+self.ds
        self.assertEqual(du_doan(ds,self.x,kieu=KIEU[1])['thi'],8)

    def test_loi(self):
        for args in [(11,7,4,3),(7,'nan',4,3),(7,7,-1,3),(7,7,4,4.1),(7,7,4,'')]:
            with self.assertRaises(ValueError):
                tao('A',2026,1,*args)

    def test_kiem_tra(self):
        r=danh_gia(self.ds,self.x)
        self.assertEqual((r['k'],r['n'],r['dung'],r['dat']),(9,73,39,67))
        self.assertEqual(sum(map(sum,r['mt'])),73)

    def test_khong_ro_ri(self):
        r=danh_gia(self.ds,self.x)
        ds=doc()
        for s in ds:
            if s.thoi_gian==(2025,2) and s.thi is not None:
                s.thi=D(0)
        self.assertEqual(r['cv'],danh_gia(ds,self.x)['cv'])

    def test_lich_su(self):
        with TemporaryDirectory() as tmp,patch.object(lich_su,'DB',Path(tmp)/'ls.db'):
            lich_su.luu(self.x,du_doan(self.ds,self.x),'mau')
            self.assertEqual(lich_su.doc()[0][-2],'B')
