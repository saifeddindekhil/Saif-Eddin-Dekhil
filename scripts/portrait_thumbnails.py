import subprocess,pathlib,json,tempfile
import gdown
from PIL import Image,ImageStat,ImageOps,ImageFilter,ImageEnhance,ImageDraw,ImageFont
projects=["1_UUhUlpozq40MbOU073NXQ_ylCpC_cWz","1f7eC1FVLXWRdqP3lDhwh10D6xvAfw1xa","1dSj0F_eI-cY9NxoB_ktDEbc46Ky4Yl4d","1wpKgI9HyBJWJ6bUHtzYx4tU3xDWVmxNA","1HdFCQuKdlb0VzaGGkqozlE_uGrOa_lnj","1YXUgcAVxWSyKaT4IRahU4YYC-D3weVKP","1EVXaa7szr1bs5bvGMZne3sYXlZW1KHjR","19CB15WKRnIQOTlzIprnlq5J7W6oAcwWq","1hFOuCxgpDy6S6sjz02ZDKR42WU3U1uLx","19OsrtenvhjXpXR2N-YAj1t1gL_y2ta3B","1S8J6GJCcAexLZvd1C6SNIGRTPu6aCskg","1hph7QYxKny47tBtcs7rLiIB_phu2uP2E","1uRQisehRjP6M2KNzoW1AIxwhrAhh39f5","1JodobbEHOzQTQB6IwMxV6V5DyrK_ymyo","1YZe_KqdzWOmlwA6Y87dcKc3EXeLuCUe_","1UfYTvRhna36BptkgwlMSVH3XKE0B9-bJ","1-BeRmVyxyEb5fuZ9P9ZiEmfSPB5sLkvX","1LraOIAMgGOyONTeC-4HL_vcaQMNxEHkI","1knf8kKeAq69-mtH6mjgWdkwL1zh39W5h"]
out=pathlib.Path('thumbnails')
out.mkdir(exist_ok=True)
report=[]
for id in projects:
    with tempfile.TemporaryDirectory() as d:
        src=str(pathlib.Path(d)/'source.mp4')
        if not gdown.download(id=id,output=src,quiet=True): raise RuntimeError(id)
        info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-show_format','-of','json',src]))
        duration=float(info['format']['duration'])
        s=info['streams'][0]
        rotation=int(next((x.get('rotation',0) for x in s.get('side_data_list',[]) if 'rotation' in x),0))
        w,h=s['width'],s['height']
        if abs(rotation)%180==90:w,h=h,w
        if w>=h:
            report.append({'id':id,'format':'horizontal','unchanged':True})
            continue
        candidates=[]
        for i,f in enumerate([.12,.25,.4,.55,.7,.85]):
            img=str(pathlib.Path(d)/f'{i}.png')
            subprocess.run(['ffmpeg','-v','error','-ss',str(duration*f),'-i',src,'-frames:v','1','-vf','scale=-2:1080','-y',img],check=True)
            im=Image.open(img).convert('RGB')
            stat=ImageStat.Stat(im.convert('L'))
            candidates.append((stat.stddev[0]-abs(stat.mean[0]-115)*.4,im))
        im=max(candidates,key=lambda x:x[0])[1]
        bg=ImageOps.fit(im,(1920,1080)).filter(ImageFilter.GaussianBlur(48))
        bg=ImageEnhance.Brightness(bg).enhance(.37)
        fg=ImageOps.contain(im,(950,1000),Image.Resampling.LANCZOS)
        x=(1920-fg.width)//2;y=(1080-fg.height)//2
        shadow=Image.new('RGBA',(1920,1080))
        draw=ImageDraw.Draw(shadow)
        draw.rounded_rectangle((x-18,y-12,x+fg.width+18,y+fg.height+16),radius=24,fill=(0,0,0,200))
        bg=Image.alpha_composite(bg.convert('RGBA'),shadow.filter(ImageFilter.GaussianBlur(20)))
        draw=ImageDraw.Draw(bg)
        draw.rectangle((x-2,y-2,x+fg.width+1,y+fg.height+1),fill=(210,210,210,255))
        bg.paste(fg,(x,y))
        font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',28)
        draw=ImageDraw.Draw(bg)
        draw.rounded_rectangle((55,55,270,112),radius=12,fill=(12,12,16,220))
        draw.text((75,66),'VERTICAL',font=font,fill='white')
        bg.convert('RGB').save(out/(id+'.webp'),quality=90)
        report.append({'id':id,'format':'vertical','cover':[1920,1080]})
(out/'portrait-report.json').write_text(json.dumps(report,indent=2))
