"""Pure Python normalization, independently testable without PostgreSQL."""
from datetime import datetime, date
from decimal import Decimal, InvalidOperation
import hashlib, hmac, json, re

REQUIRED='trans_date_trans_time cc_num merchant category amt first last city state zip job dob trans_num'.split()
def normalize(row, secret):
    r={k:row[k].strip() for k in REQUIRED}
    if not all(r.values()): raise ValueError('Missing required field')
    if not re.fullmatch(r'[0-9]{4,19}',r['cc_num']): raise ValueError('Invalid card digits')
    if not re.fullmatch(r'[A-Z]{2}',r['state']): raise ValueError('Invalid state')
    if not re.fullmatch(r'[0-9]{1,5}',r['zip']): raise ValueError('Invalid postal code')
    postal=r['zip'].zfill(5)
    dob=date.fromisoformat(r['dob']); ts=datetime.fromisoformat(r['trans_date_trans_time'])
    if dob<date(1900,1,1) or dob>ts.date() or ts.tzinfo is not None: raise ValueError('Invalid date')
    amt=Decimal(r['amt'])
    if not amt.is_finite() or not 0<amt<=100000 or amt!=amt.quantize(Decimal('0.01')): raise ValueError('Invalid amount')
    def token(kind, val):
        return hmac.new(secret, (kind+':'+val).encode('utf-8'), hashlib.sha256).hexdigest()
    person=json.dumps([r['first'],r['last'],r['dob'],r['city'],r['state'],postal],ensure_ascii=False,separators=(',',':'))
    return (r['state'],r['city'],r['job'],token('client',person),r['first'],r['last'],dob,postal,token('card',r['cc_num']),r['cc_num'][-4:],r['merchant'],r['category'],r['trans_num'],ts,amt)
