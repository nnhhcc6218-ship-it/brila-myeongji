import json,sys,soundfile as sf
from kokoro_onnx import Kokoro
E,K=sys.argv[1],sys.argv[2]
k=Kokoro(K+'/kokoro-v1.0.onnx',K+'/voices-v1.0.bin')
for l in json.load(open(E+'/lines.json')):
    s,sr=k.create(l['text'],voice='am_michael',speed=0.9,lang='en-us'); sf.write(f"{E}/voice/{l['i']:02d}.wav",s,sr)
print('done')
