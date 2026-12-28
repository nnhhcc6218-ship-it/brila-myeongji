import subprocess,json,os
from concurrent.futures import ThreadPoolExecutor
import sys
E=sys.argv[1]; OUT=sys.argv[2]; S='/tmp/claude-0/s/326163328685/scratchpad'
seg=f'{S}/zseg_'+os.path.basename(E); os.makedirs(seg,exist_ok=True)
def dur(f): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
L=json.load(open(E+'/lines.json')); M=json.load(open(E+'/meta.json')) if os.path.exists(E+'/meta.json') else {'flash':True}; lst=[]
def render(nl):
  n,l=nl
  i=l['i']; a=f"{E}/voice/{i:02d}.wav"; D=round(dur(a)+0.75+(1.2 if i==len(L) else 0)+(0.9 if l['card'] else 0),2); fr=int(D*30)
  img=l['img']
  k=n%4; sp=round(0.14/fr,6)
  if k==0: z=f"1.0+{sp}*on"; x="iw/2-(iw/zoom/2)"
  elif k==1: z=f"1.14-{sp}*on"; x="iw/2-(iw/zoom/2)"
  elif k==2: z="1.14"; x=f"(iw-iw/zoom)*on/{fr}"
  else: z="1.14"; x=f"(iw-iw/zoom)*(1-on/{fr})"
  base=f"[0:v]scale=3840:2160,zoompan=z='{z}':x='{x}':y='ih/2-(ih/zoom/2)':d={fr}:s=1920x1080:fps=30"
  if l['card'] in ('title','end') or l['card'].startswith('rating'): base+=",gblur=sigma=14"
  if i==2 and M.get('flash',True): base+=",crop=1880:1060:'20+14*sin(t*45)*lt(t,0.7)':'10+10*cos(t*38)*lt(t,0.7)',scale=1920:1080"
  base+=",format=rgba[bg];"
  fx=""
  if i==1 and M.get('flash',True):
    fx="color=white:s=1920x1080:d=%s,format=rgba,colorchannelmixer=aa=0.75[w];[bg][w]overlay=enable='between(t,3.55,3.68)+between(t,3.85,3.95)'[bg];"%D
  vf=base+fx+"[bg][1:v]overlay=0:0,format=yuv420p"
  if i==1: vf+=",fade=t=in:st=0:d=0.5"
  if i==len(L): vf+=f",fade=t=out:st={D-0.8}:d=0.8"
  vf+="[v];[2:a]adelay=250|250,apad,atrim=0:%s,aformat=sample_rates=48000:channel_layouts=stereo[a]"%D
  out=f'{seg}/{i:02d}.mp4'
  subprocess.run(['ffmpeg','-y','-v','error','-loop','1','-framerate','30','-i',f'{E}/frames/{img}.png','-i',f'{S}/zcap/z{i:02d}.png','-i',a,
    '-filter_complex',vf,'-map','[v]','-map','[a]','-t',str(D),'-c:v','libx264','-preset','medium','-crf','19','-r','30','-c:a','aac','-b:a','192k',out],check=True)
  return f"file '{out}'"
with ThreadPoolExecutor(3) as ex: lst=list(ex.map(render,enumerate(L)))
open(f'{seg}/list.txt','w').write('\n'.join(lst))
subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',f'{seg}/list.txt','-c','copy',f'{seg}/voiceonly.mp4'],check=True)
T=dur(f'{seg}/voiceonly.mp4')
af=(f"[1:a]volume=0.32,afade=t=in:d=1.5,afade=t=out:st={T-2.5}:d=2.5,aformat=sample_rates=48000:channel_layouts=stereo[m];"
    "[0:a]asplit=2[v1][v2];[m][v1]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md];"
    "[v2][md]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
subprocess.run(['ffmpeg','-y','-v','error','-i',f'{seg}/voiceonly.mp4','-stream_loop','-1','-i',f'{E}/music.mp3','-filter_complex',af,
  '-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(T),'-movflags','+faststart',OUT],check=True)
print('total',round(T,2))
