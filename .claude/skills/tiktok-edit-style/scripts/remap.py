"""Dời mốc thời gian (overlay, caption, sfx, flash, shots) từ timeline giọng cũ sang timeline giọng mới.
remap.py old_track.json new_track.json special.json -> in hàm map; dùng như module."""
import json,bisect
def build(old,new,special):
    O=json.load(open(old))['pieces']; N=json.load(open(new))['pieces']
    sp=json.load(open(special)) if special else []   # [{"raw":[a,b],"new_piece":"P1n"}]
    def raw2new(r):
        for s in sp:
            a,b=s['raw']
            if a<=r<=b:
                p=[x for x in N if x['name']==s['new_piece']][0]
                return p['at']+(r-a)/(b-a)*(p['end']-p['at'])
        best=None
        for p in N:
            if s_ok(p) and p['raw_in']<=r<=p['raw_out']: return p['at']+r-p['raw_in']
        # trong vùng bị xoá: về điểm cuối mảnh trước
        prev=[p for p in N if s_ok(p) and p['raw_out']<=r]
        return max(prev,key=lambda p:p['raw_out'])['end'] if prev else 0
    names_sp={s['new_piece'] for s in sp}
    def s_ok(p): return p['name'] not in names_sp
    def f(t):
        if t<=O[0]['at']: return t*(N[0]['at']/O[0]['at'] if O[0]['at'] else 1)
        for i,p in enumerate(O):
            if p['at']<=t<=p['end']: return raw2new(p['raw_in']+t-p['at'])
            nxt=O[i+1]['at'] if i+1<len(O) else 1e9
            if p['end']<t<nxt:
                e=raw2new(p['raw_out']); 
                if i+1<len(O):
                    s2=raw2new(O[i+1]['raw_in']); frac=(t-p['end'])/(nxt-p['end']); return e+frac*(s2-e)
                return e+(t-p['end'])
        return t
    return f
