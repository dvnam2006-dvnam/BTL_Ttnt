from unittest import TestCase
from unittest.mock import patch
from tempfile import TemporaryDirectory
from pathlib import Path
from core import dong_gop as dg
from core.du_lieu import tao
from core.knn import du_doan,loc


class TestDongGop(TestCase):
    def setUp(self):
        temp=TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        p=patch.object(dg,'TEP',Path(temp.name)/'nguoi_dung.csv')
        p.start()
        self.addCleanup(p.stop)

    def sv(self,ma='AN01',thi='8.2',nghi=4,nam=2026):
        return tao('Trí tuệ nhân tạo',nam,1,7,8,nghi,3,thi,ma)

    def test_nam(self):
        for text in ['2026','2026-2027','2026–2027']:
            self.assertEqual(dg.nam_hoc(text),2026)
        with self.assertRaises(ValueError):
            dg.nam_hoc('2026–2029')

    def test_bo_trong(self):
        dg.luu_diem(self.sv(thi=''))
        dg.luu_diem(self.sv(nghi=13))
        self.assertFalse(dg.doc_them())

    def test_diem_khong(self):
        dg.luu_diem(self.sv(thi='0'))
        self.assertEqual(dg.doc_them()[0].thi,0)

    def test_luu_lai(self):
        dg.luu_diem(self.sv())
        dg.luu_diem(self.sv())
        with self.assertRaises(ValueError):
            dg.luu_diem(self.sv(thi=9))
        self.assertEqual(len(dg.doc_them()),1)
        self.assertEqual(str(dg.doc_them()[0].thi),'8.2')

    def test_so_sanh(self):
        dg.luu_diem(self.sv())
        ds=dg.ket_hop()
        self.assertEqual(len(ds),901)
        nguoi_sau=self.sv('AN02','')
        self.assertEqual(str(du_doan(ds,nguoi_sau,1)['thi']),'8.2')
        self.assertNotEqual(du_doan(ds,self.sv(),1)['gan'][0][1].ma,'AN01')
        self.assertNotIn('AN01',[s.ma for s in loc(ds,nguoi_sau)])
        self.assertFalse(du_doan(dg.doc_them(),nguoi_sau,1,gan_nhat=True)['gan'])

    def test_tuong_lai(self):
        dg.luu_diem(self.sv(nam=2027))
        self.assertFalse(du_doan(dg.doc_them(),self.sv('AN02'),1)['gan'])

    def test_tu_tao(self):
        ma=dg.ma_an_danh('')
        self.assertTrue(ma.startswith('ND-'))
        dg.luu_diem(self.sv(ma))
        self.assertEqual(dg.doc_them()[0].ma,ma)
