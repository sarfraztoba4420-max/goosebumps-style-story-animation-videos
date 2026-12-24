"""All checks for a finished reel at once. usage: python3 check.py REEL   (report on screen, contact sheet in REEL/render/check.png)
size, length, frozen or black pictures, loudness, flicker, and speech recognition of the final mix against the script"""
import sys,os,re,json,difflib,subprocess as sp
T=sys.argv[1].strip('/');X={};exec(open(T+'/cues.py').read(),X);F=f"{T}/{T}_{X.get('VER','v1')}.mp4";CUT=X['CUT']
HEAR='''import sys,numpy as np,subprocess as sp
from faster_whisper import WhisperModel
a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
print(' '.join(s.text.strip() for s in WhisperModel('base.en',device='cpu',compute_type='int8',cpu_threads=2).transcribe(a,beam_size=5,condition_on_previous_text=False)[0]))'''
J=dict(info=['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,r_frame_rate,nb_frames:format=duration,size','-of','json',F],
 still=['ffmpeg','-i',F,'-map','0:v','-vf','scale=270:-2,freezedetect=n=0.0012:d=0.25,blackdetect=d=0.04:pix_th=0.06','-f','null','-'],
 loud=['ffmpeg','-nostats','-i',F,'-map','0:a','-af','ebur128=peak=true','-f','null','-'],
 sheet=['ffmpeg','-v','error','-y','-i',F,'-vf',f'fps={40/(CUT[-1]+X.get('LOOP',0)/24):.4f},scale=300:-2,tile=10x4','-frames:v','1',T+'/render/check.png'],
 flicker=[sys.executable,'flicker.py',T+'/render'],hear=[sys.executable,'-c',HEAR,F])
P={k:sp.Popen(c,stdout=sp.PIPE,stderr=sp.STDOUT if k!='hear' else sp.DEVNULL,text=True) for k,c in J.items()};O={k:p.communicate()[0] for k,p in P.items()}
i=json.loads(O['info']);v,a=i['streams'][:2];d=float(i['format']['duration']);print(F,f"{v['width']}x{v['height']} {v['codec_name']} {v['r_frame_rate']} fps, {v['nb_frames']} frames, sound {a['codec_name']}, {d:.2f}s (planned {CUT[-1]+X.get('LOOP',0)/24:.2f}), {int(i['format']['size'])/1e6:.1f} MB")
print('frozen or black:',re.findall(r'(?:freeze_start|black_start):\s*([\d.]+)',O['still']) or 'none');L=O['loud'];print('loudness:',re.findall(r'I:\s+(-?[\d.]+ LUFS)',L)[-1:],'range',re.findall(r'LRA:\s+([\d.]+ LU)',L)[-1:],'peak',re.findall(r'Peak:\s+(-?[\d.]+ dBFS)',L)[-1:])
print('flicker:',O['flicker'].strip());k=lambda s:re.sub(r"[^a-z0-9 ]",'',s.lower().replace('-',' ')).split();A,B=k(open(T+'/script.txt').read()),k(O['hear']);m=difflib.SequenceMatcher(None,A,B,autojunk=False)
print(f'speech: {m.ratio()*100:.0f}% match; differences:',[(' '.join(A[p:q]),' '.join(B[r:s])) for t,p,q,r,s in m.get_opcodes() if t!='equal'] or 'none');print('sheet',O['sheet'].strip() or 'ok')
if X.get('LOOP'):
    import numpy as np
    a=np.frombuffer(sp.run(['ffmpeg','-v','error','-i',F,'-vf','scale=108:144,crop=108:100:0:0','-pix_fmt','rgb24','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,100,108,3).astype(float);d=np.abs(np.diff(a,axis=0)).mean((1,2,3))
    print('loop: last to first frame differs %.2f; usual step between frames %.2f'%(np.abs(a[-1]-a[0]).mean(),np.median(d)))
