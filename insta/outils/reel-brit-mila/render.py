import asyncio, sys, subprocess, os
from playwright.async_api import async_playwright
name, t0, t1 = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
FPS=30
async def main():
    f0, f1 = round(t0*FPS), round(t1*FPS)
    tmp=f'/tmp/brit3/out/{name}.part.mp4'; out=f'/tmp/brit3/out/{name}.mp4'
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r',str(FPS),tmp],stdin=subprocess.PIPE)
    async with async_playwright() as pw:
        b=await pw.chromium.launch()
        pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto('file:///tmp/brit3/reel.html'); await pg.evaluate('window.ready')
        for f in range(f0,f1):
            await pg.evaluate(f'render({f/FPS})')
            ff.stdin.write(await pg.screenshot(type='jpeg',quality=92))
        await b.close()
    ff.stdin.close(); rc=ff.wait()
    if rc==0: os.replace(tmp,out); print(name,'ok',f1-f0,'frames')
    else: print(name,'FAILED',rc)
asyncio.run(main())
