import pathlib,tempfile,subprocess
import gdown
ids=["1_UUhUlpozq40MbOU073NXQ_ylCpC_cWz","1f7eC1FVLXWRdqP3lDhwh10D6xvAfw1xa","1dSj0F_eI-cY9NxoB_ktDEbc46Ky4Yl4d","1HdFCQuKdlb0VzaGGkqozlE_uGrOa_lnj","1YXUgcAVxWSyKaT4IRahU4YYC-D3weVKP","1EVXaa7szr1bs5bvGMZne3sYXlZW1KHjR","19OsrtenvhjXpXR2N-YAj1t1gL_y2ta3B","1S8J6GJCcAexLZvd1C6SNIGRTPu6aCskg","1-BeRmVyxyEb5fuZ9P9ZiEmfSPB5sLkvX"]
out=pathlib.Path('media')
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as tmp:
    d=pathlib.Path(tmp)
    clips=[]
    for i,id in enumerate(ids):
        src=d/f'{i}.mp4'
        if not gdown.download(id=id,output=str(src),quiet=True): raise RuntimeError(id)
        dur=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',str(src)]))
        clip=d/f'clip{i}.mp4'
        subprocess.run(['ffmpeg','-v','error','-ss',str(max(0,min(dur*.35,dur-5))),'-i',str(src),'-t','5','-an','-vf','scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720,fps=24,setsar=1,tpad=stop_mode=clone:stop_duration=5,fade=t=in:st=0:d=0.2,fade=t=out:st=4.8:d=0.2','-c:v','libx264','-pix_fmt','yuv420p','-crf','23','-preset','fast','-y',str(clip)],check=True)
        clips.append(clip)
    manifest=d/'concat.txt'
    manifest.write_text(''.join("file '"+str(p)+"'\n" for p in clips))
    subprocess.run(['ffmpeg','-v','error','-f','concat','-safe','0','-i',str(manifest),'-c','copy','-movflags','+faststart','-y',str(out/'showreel.mp4')],check=True)
