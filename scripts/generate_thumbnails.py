import subprocess, pathlib, json
import gdown
from PIL import Image, ImageStat
import tempfile
projects=["1_UUhUlpozq40MbOU073NXQ_ylCpC_cWz","1f7eC1FVLXWRdqP3lDhwh10D6xvAfw1xa","1dSj0F_eI-cY9NxoB_ktDEbc46Ky4Yl4d","1wpKgI9HyBJWJ6bUHtzYx4tU3xDWVmxNA","1HdFCQuKdlb0VzaGGkqozlE_uGrOa_lnj","1YXUgcAVxWSyKaT4IRahU4YYC-D3weVKP","1EVXaa7szr1bs5bvGMZne3sYXlZW1KHjR","19CB15WKRnIQOTlzIprnlq5J7W6oAcwWq","1hFOuCxgpDy6S6sjz02ZDKR42WU3U1uLx","19OsrtenvhjXpXR2N-YAj1t1gL_y2ta3B","1S8J6GJCcAexLZvd1C6SNIGRTPu6aCskg","1hph7QYxKny47tBtcs7rLiIB_phu2uP2E","1uRQisehRjP6M2KNzoW1AIxwhrAhh39f5","1JodobbEHOzQTQB6IwMxV6V5DyrK_ymyo","1YZe_KqdzWOmlwA6Y87dcKc3EXeLuCUe_","1UfYTvRhna36BptkgwlMSVH3XKE0B9-bJ","1-BeRmVyxyEb5fuZ9P9ZiEmfSPB5sLkvX","1LraOIAMgGOyONTeC-4HL_vcaQMNxEHkI","1knf8kKeAq69-mtH6mjgWdkwL1zh39W5h"]
out=pathlib.Path('thumbnails')
out.mkdir(exist_ok=True)
for id in projects:
    try:
        with tempfile.TemporaryDirectory() as d:
            src=str(pathlib.Path(d)/'source.mp4')
            if not gdown.download(id=id,output=src,quiet=True): continue
            duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
            candidates=[]
            for i,f in enumerate([.12,.25,.4,.55,.7,.85]):
                img=str(pathlib.Path(d)/f'{i}.jpg')
                subprocess.run(['ffmpeg','-v','error','-ss',str(duration*f),'-i',src,'-frames:v','1','-vf','scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720','-y',img],check=True)
                im=Image.open(img).convert('RGB')
                stat=ImageStat.Stat(im.convert('L'))
                candidates.append((stat.stddev[0]-abs(stat.mean[0]-115)*.4,img))
            Image.open(max(candidates)[1]).save(out/(id+'.webp'),quality=85)
    except Exception as e:
        print(id,e)
