import unittest
from normalize import normalize
from decimal import Decimal

ROW=dict(trans_date_trans_time='2019-01-01 10:00:00',cc_num='9000000000001234',merchant='Shop',category='food',amt='25.50',first='A',last='B',city='Boston',state='MA',zip='2108',job='Teacher',dob='1990-01-01',trans_num='example')
class TestNormalize(unittest.TestCase):
    def test_valid(self):
        row=normalize(ROW,b'0123456789abcdef');self.assertEqual(row[7],'02108');self.assertEqual(row[9],'1234');self.assertEqual(row[-1],Decimal('25.50'));self.assertNotIn(ROW['cc_num'],row);self.assertEqual(len(row[8]),64)
    def test_repeat(self): self.assertEqual(normalize(ROW,b'0123456789abcdef'),normalize(ROW,b'0123456789abcdef'))
    def test_bad_amount(self):
        for a in ('-1','0','NaN','100001','0.001'):
            with self.subTest(a=a),self.assertRaises(ValueError): normalize(dict(ROW,amt=a),b'0123456789abcdef')
    def test_bad_key(self):
        with self.assertRaises(ValueError): normalize(dict(ROW,trans_num=''),b'0123456789abcdef')
if __name__=='__main__': unittest.main()
