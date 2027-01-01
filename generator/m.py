import sys,subprocess,os
from playwright.sync_api import sync_playwright
os.makedirs('out',exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch();g=b.new_page(viewport={'width':1080,'height':1920});errs=[];g.on('pageerror',lambda e:print('ERR',e));g.goto('file:///home/claude/day6/multi.html')
    vs=g.evaluate("Object.keys(V)")
    if sys.argv[1]=='test':
        n=0
        for v in vs:
            d=g.evaluate(f"dur('{v}')")
            for t in ((0,d-.8) ):
                g.evaluate(f"draw('{v}',{t})");g.screenshot(path=f"m{n:02}.png");n+=1
        g.evaluate("draw('17-beginner-mistakes',7)");g.screenshot(path="m18.png")
        subprocess.run("ffmpeg -y -v error -framerate 1 -i m%02d.png -vf scale=270:-1,tile=7x3 -frames:v 1 msheet.png",shell=True)
    else:
        a,m=int(sys.argv[1]),int(sys.argv[2])
        for i,v in enumerate(vs):
            if i%m!=a: continue
            d=g.evaluate(f"dur('{v}')");r=[1,1.06,.94][i%3]
            f=subprocess.Popen(["ffmpeg","-y","-v","error","-f","image2pipe","-framerate","30","-c:v","mjpeg","-i","-","-stream_loop","1","-i","a.wav","-vf","format=yuv420p","-af",f"asetrate={int(44100*r)},aresample=44100,afade=t=out:st={d-.6}:d=0.6","-t",str(d),"-c:v","libx264","-crf","20","-preset","veryfast","-c:a","aac","-b:a","128k","-movflags","+faststart",f"out/tmp{a}.mp4"],stdin=subprocess.PIPE)
            for n in range(round(d*30)):
                g.evaluate(f"draw('{v}',{n/30})");f.stdin.write(g.screenshot(type='jpeg',quality=92))
            f.stdin.close();assert f.wait()==0;os.rename(f"out/tmp{a}.mp4",f"out/{v}.mp4");print(v,round(d,1))
