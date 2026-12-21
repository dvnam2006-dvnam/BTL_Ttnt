import sqlite3
from contextlib import closing
from datetime import datetime
from .du_lieu import GOC

DB = GOC/'data'/'lich_su.db'


def truy_van(sql,tham_so=()):
    with closing(sqlite3.connect(DB)) as db:
        db.execute('''CREATE TABLE IF NOT EXISTS lich_su (
            id INTEGER PRIMARY KEY, luc TEXT, mon TEXT, ky TEXT, tx1 TEXT, tx2 TEXT,
            nghi INTEGER, gpa TEXT, can TEXT, thi TEXT, tong TEXT, chu TEXT, cau_hinh TEXT)''')
        rows = db.execute(sql,tham_so).fetchall()
        db.commit()
        return rows


def luu(x,r,cau_hinh):
    truy_van('INSERT INTO lich_su VALUES(NULL,?,?,?,?,?,?,?,?,?,?,?,?)',
             (datetime.now().strftime('%d/%m/%Y %H:%M'),x.mon,x.ky_hoc,str(x.a),str(x.b),
              x.nghi,str(x.gpa),str(r['moc']['D']),f"{r['thi']:.3f}",f"{r['tong']:.4f}",r['chu'],cau_hinh))


def doc():
    return [row[1:] for row in truy_van('SELECT * FROM lich_su ORDER BY id DESC')]
