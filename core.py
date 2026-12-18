from __future__ import annotations
import json, hashlib, re

def obj(value, required, optional=()):
    if not isinstance(value,dict) or not required.issubset(value) or set(value)-set(required)-set(optional):
        raise ValueError("invalid object fields")

def label(value):
    if not isinstance(value,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:-]{0,119}",value):
        raise ValueError("invalid identifier")
    return value

def labels(value):
    if not isinstance(value,list) or len(value)>10000: raise ValueError("invalid identifiers")
    result=[label(x) for x in value]
    if len(set(result))!=len(result): raise ValueError("duplicate identifier")
    return sorted(result)

def integer(value, lo, hi):
    if type(value) is not int or not lo<=value<=hi: raise ValueError("integer out of range")
    return value

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()).hexdigest()
def evaluate(d):
    obj(d,{'job','receipt'})
    j=d['job']; r=d['receipt']; obj(j,{'id','link','state'}); label(j['id'])
    if j['link'] is not None: label(j['link'])
    if j['state'] not in ('queued','running','waiting','held','done'): raise ValueError("invalid state")
    if not isinstance(r,dict): raise ValueError("receipt must be object")
    def result(state,reason): return {'state':state,'reason':reason,'replay':False}
    if j['state']=='done': return result('done','terminal')
    if j['state']=='queued' and j['link'] is None and not r: return result('queued','not_dispatched')
    if not j['link'] or not r: return result('held','missing_receipt')
    obj(r,{'id','state'},{'verified'})
    if r['id']!=j['link'] or r.get('verified') is not True: return result('held','receipt_unverified')
    if r['state']=='done': return result('done','verified_completion')
    if r['state'] in ('reserved','queued','running'): return result('waiting','downstream_pending')
    return result('held','downstream_not_confirmed')
