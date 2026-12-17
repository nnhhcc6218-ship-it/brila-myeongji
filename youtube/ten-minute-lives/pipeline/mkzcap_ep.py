import json,sys,html
E,out=sys.argv[1],sys.argv[2]
L=json.load(open(E+'/lines.json'))
import os
M=json.load(open(E+'/meta.json')) if os.path.exists(E+'/meta.json') else {'title_html':'What If <b>Zeus</b><br>Was Your Dad?'}
h=['''<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,900;1,9..144,600&family=Inter:wght@800&display=swap" rel="stylesheet">
<style>body{margin:0;background:transparent}
.f{position:relative;width:1920px;height:1080px;overflow:hidden}
.cap{position:absolute;left:120px;right:120px;bottom:64px;text-align:center}
.cap span{display:inline;background:rgba(8,20,28,.78);color:#fff;font-family:Inter;font-weight:800;font-size:46px;line-height:1.55;padding:8px 22px;border-radius:12px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.age{position:absolute;left:64px;top:56px;background:#f4c55a;color:#0b2029;font-family:Fraunces;font-weight:900;font-size:76px;padding:4px 34px;border:6px solid #0b2029;border-radius:16px;box-shadow:0 8px 0 #0b2029}
.wm{position:absolute;right:56px;top:52px;color:#fbecc8;font-family:Fraunces;font-weight:900;font-size:30px;opacity:.85;text-shadow:0 2px 8px #000}
.card{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;background:radial-gradient(ellipse at center,rgba(11,32,41,.55),rgba(5,14,20,.92))}
.big{font-family:Fraunces;font-weight:900;font-size:120px;color:#fbecc8;text-align:center;line-height:1.02;text-shadow:0 8px 0 #000}
.big b{color:#f4c55a}
.sub{margin-top:28px;font-family:Fraunces;font-style:italic;font-weight:600;font-size:50px;color:#e6f1f2}
.rate{font-family:Inter;font-weight:800;font-size:64px;color:#fbecc8;letter-spacing:4px}
.stars{margin-top:18px;font-size:170px;color:#f4c55a;letter-spacing:10px;text-shadow:0 8px 0 #000}
.stars s{color:#4a5a63;text-decoration:none}
</style></head><body>''']
for l in L:
  i=l['i']; c=l['card']; inner=''
  if c=='title': inner='<div class="card"><div class="big">'+M['title_html']+'</div><div class="sub">Your entire life in 10 minutes.</div></div>'
  elif c.startswith('rating'):
    n=int(c.split(':')[1]); inner=f'<div class="card"><div class="rate">{M.get('rating_label','DAD RATING')}</div><div class="stars">{"★"*n}<s>{"★"*(5-n)}</s></div></div>'
  elif c=='end': inner='<div class="card"><div class="big" style="font-size:96px">Who should be<br>your parent <b>next?</b></div><div class="sub">Tell me in the comments &middot; Subscribe for another life</div></div>'
  elif c: inner=f'<div class="age">{c}</div>'
  h.append(f'<div class="f" id="z{i:02d}">{inner}<div class="wm">Ten Minute Lives</div><div class="cap"><span>{html.escape(l["text"])}</span></div></div>')
h.append('</body></html>'); open(out,'w').write(''.join(h))
