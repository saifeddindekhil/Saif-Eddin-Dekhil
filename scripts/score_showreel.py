import math,wave,array,subprocess,tempfile,pathlib
sr=22050
src='media/showreel.mp4'
duration=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]))
with tempfile.TemporaryDirectory() as tmp:
    wav=str(pathlib.Path(tmp)/'score.wav')
    samples=array.array('h')
    chords=[(55,82.41,110,130.81),(43.65,65.41,87.31,110),(65.41,98,130.81,164.81),(49,73.42,98,146.83)]
    for i in range(int(sr*duration)):
        t=i/sr
        beat=t%0.625
        chord=chords[int(t/5)%4]
        pad=sum(math.sin(2*math.pi*f*t+0.15*math.sin(t*.7)) for f in chord)/4
        pulse=math.sin(2*math.pi*55*t)*math.exp(-beat*12)
        arp=math.sin(2*math.pi*chord[int(t/.3125)%4]*4*t)*math.exp(-(t%.3125)*9)
        env=min(1,t/1.5,max(0,(duration-t)/2))
        samples.append(int(32767*env*(.16*pad+.12*pulse+.055*arp)))
    with wave.open(wav,'wb') as w:
        w.setparams((1,2,sr,0,'NONE','not compressed'))
        w.writeframes(samples.tobytes())
    out='media/showreel-scored.mp4'
    subprocess.run(['ffmpeg','-v','error','-i',src,'-i',wav,'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','128k','-shortest','-movflags','+faststart','-y',out],check=True)
