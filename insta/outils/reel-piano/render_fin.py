import asyncio, subprocess, pathlib, os
from playwright.async_api import async_playwright
H=pathlib.Path(__file__).resolve().parent; FPS=30; DUR=6.55
async def main():
    tmp=str(H/'out/fin.part.mp4'); os.makedirs(H/'out',exist_ok=True)
    ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r',str(FPS),tmp],stdin=subprocess.PIPE)
    async with async_playwright() as p:
        b=await p.chromium.launch(); pg=await b.new_page(viewport={'width':1080,'height':1920})
        await pg.goto((H/'fin.html').as_uri()); await pg.evaluate('window.ready')
        for f in range(round(DUR*FPS)):
            await pg.evaluate(f'render({f/FPS})'); ff.stdin.write(await pg.screenshot(type='jpeg',quality=92))
        await b.close()
    ff.stdin.close(); assert ff.wait()==0; os.replace(tmp,H/'out/fin.mp4'); print('fin ok')
asyncio.run(main())
