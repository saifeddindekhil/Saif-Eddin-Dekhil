import pathlib, tempfile, subprocess
import gdown
ids=['1_UUhUlpozq40MbOU073NXQ_ylCpC_cWz','1f7eC1FVLXWRdqP3lDhwh10D6xvAfw1xa','1dSj0F_eI-cY9NxoB_ktDEbc46Ky4Yl4d','1YXUgcAVxWSyKaT4IRahU4YYC-D3weVKP']
out=pathlib.Path('media')
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as d:
    d=pathlib.Path(d)
    clips=[]
    for i,id in enumerate(ids):
        src=d/f'{i}.mp4'
        try:
            if not gdown.download(id=id,output=str(src),quiet=True): continue
            dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(src)]))
            clip=d/f'clip{i}.mp4'
            subprocess.run(['ffmpeg','-v','error','-ss',str(dur*.28),'-i',str(src),'-t','4','-an','-vf','scale=960:540:force_original_aspect_ratio=increase,crop=960:540,fps=24,setsar=1,fade=t=in:st=0:d=0.35,fade=t=out:st=3.65:d=0.35','-c:v','libx264','-pix_fmt','yuv420p','-crf','25','-preset','fast','-y',str(clip)],check=True)
            clips.append(clip)
        except Exception as e: print(id,e)
    if len(clips)<2: raise RuntimeError('Insufficient source clips')
    manifest=d/'concat.txt'
    manifest.write_text(''.join("file '"+str(p)+"'\n" for p in clips))
    subprocess.run(['ffmpeg','-v','error','-f','concat','-safe','0','-i',str(manifest),'-c','copy','-movflags','+faststart','-y',str(out/'hero.mp4')],check=True)
