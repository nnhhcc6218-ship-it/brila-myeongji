# Vertical Shorts from a long-form episode: python3 shorts.py EP_DIR shorts.json WORK_DIR
import json,sys,os,subprocess,html
E,SJ,W=sys.argv[1],sys.argv[2],sys.argv[3]; os.makedirs(W,exist_ok=True)
HERE=os.path.dirname(os.path.abspath(__file__))
L={l['i']:l for l in json.load(open(E+'/lines.json'))}; SH=json.load(open(SJ))
M=json.load(open(E+'/meta.json')) if os.path.exists(E+'/meta.json') else {}
FULL=M.get('title_plain','What If Zeus Was Your Dad?')
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
css='''<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,900;1,9..144,600&family=Inter:wght@800;900&display=swap" rel="stylesheet">
<style>body{margin:0;background:transparent}.f{position:relative;width:1080px;height:1920px;overflow:hidden}
.g{position:absolute;inset:0;background:linear-gradient(rgba(5,14,20,.75),rgba(5,14,20,0) 22%,rgba(5,14,20,0) 55%,rgba(5,14,20,.55) 80%)}
.hook{position:absolute;left:60px;right:60px;top:210px;text-align:center;font-family:Fraunces;font-weight:900;font-size:76px;line-height:1.05;color:#fbecc8;text-shadow:0 6px 0 #000,0 0 26px #000}
.hook b{color:#f4c55a}
.age{position:absolute;left:50%;transform:translateX(-50%);top:470px;background:#f4c55a;color:#0b2029;font-family:Fraunces;font-weight:900;font-size:64px;padding:2px 30px;border:6px solid #0b2029;border-radius:16px;box-shadow:0 7px 0 #0b2029}
.cap{position:absolute;left:70px;right:70px;top:1180px;text-align:center}
.cap span{display:inline;background:rgba(8,20,28,.82);color:#fff;font-family:Inter;font-weight:900;font-size:56px;line-height:1.5;padding:8px 22px;border-radius:14px;-webkit-box-decoration-break:clone;box-decoration-break:clone}
.wm{position:absolute;left:0;right:0;top:1100px;text-align:center;color:#f4c55a;font-family:Fraunces;font-weight:900;font-size:36px;text-shadow:0 2px 8px #000}
</style>'''
for s in SH:
  sid=s['id']; d=f'{W}/{sid}'; os.makedirs(d,exist_ok=True)
  h=['<!doctype html><html><head><meta charset="utf-8">'+css+'</head><body>']
  for k,i in enumerate(s['lines']):
    l=L[i]; age=f'<div class="age">{l["card"]}</div>' if l['card'].startswith('AGE') else ''
    wm='Full life: '+FULL if k==len(s['lines'])-1 else 'Ten Minute Lives'
    y=s.get("cap_top",{}).get(str(i)); ct=f' style="top:{y}px"' if y else ''; wt=f' style="top:{y-70}px"' if y else ''  # optional per-line caption height
    h.append(f'<div class="f" id="v{i:02d}"><div class="g"></div><div class="hook">{s["hook"]}</div>{age}<div class="cap"{ct}><span>{html.escape(l["text"])}</span></div><div class="wm"{wt}>{wm}</div></div>')
  open(f'{d}/ov.html','w').write(''.join(h)+'</body></html>')
  subprocess.run(['node',f'{HERE}/zshot_v.js',f'{d}/ov.html',d],check=True)
  lst=[]
  for k,i in enumerate(s['lines']):
    l=L[i]; a=f'{E}/voice/{i:02d}.wav'; D=round(dur(a)+0.4+(0.8 if k==len(s['lines'])-1 else 0),2)
    span=500; x0=1166-span//2
    x=f"{x0}+{span}*t/{D}" if k%2==0 else f"{x0+span}-{span}*t/{D}"
    vf=(f"[0:v]scale=-2:1920,crop=1080:1920:'{x}':0,format=rgba[bg];[bg][1:v]overlay=0:0,format=yuv420p")
    if k==0: vf+=",fade=t=in:st=0:d=0.3"
    if k==len(s['lines'])-1: vf+=f",fade=t=out:st={D-0.6}:d=0.6"
    vf+=f"[v];[2:a]adelay=150|150,apad,atrim=0:{D},aformat=sample_rates=48000:channel_layouts=stereo[a]"
    o=f'{d}/{i:02d}.mp4'
    subprocess.run(['ffmpeg','-y','-v','error','-loop','1','-framerate','30','-i',f'{E}/frames/{l["img"]}.png','-i',f'{d}/v{i:02d}.png','-i',a,'-filter_complex',vf,
      '-map','[v]','-map','[a]','-t',str(D),'-c:v','libx264','-preset','medium','-crf','20','-r','30','-c:a','aac','-b:a','192k',o],check=True)
    lst.append(f"file '{o}'")
  open(f'{d}/list.txt','w').write('\n'.join(lst))
  subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',f'{d}/list.txt','-c','copy',f'{d}/vo.mp4'],check=True)
  T=dur(f'{d}/vo.mp4')
  af=(f"[1:a]volume=0.32,afade=t=in:d=1,afade=t=out:st={T-1.5}:d=1.5,aformat=sample_rates=48000:channel_layouts=stereo[m];"
      "[0:a]asplit=2[v1][v2];[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
      "[v2][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
  out=f'{E}/shorts/{sid}.mp4'; os.makedirs(f'{E}/shorts',exist_ok=True)
  subprocess.run(['ffmpeg','-y','-v','error','-i',f'{d}/vo.mp4','-stream_loop','-1','-i',f'{E}/music.mp3','-filter_complex',af,
    '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(T),'-movflags','+faststart',out],check=True)
  print(sid,round(T,1))
