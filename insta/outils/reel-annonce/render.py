"""Film reel.html frame by frame (30 fps, 1080x1920) into one MP4 per scene."""
import asyncio, os, subprocess, sys
from playwright.async_api import async_playwright

FPS = 30
SCENES = {"s1": (0.0, 3.0), "s2": (3.0, 12.0), "s3": (12.0, 19.5), "s4": (19.5, 22.5), "s5": (22.5, 28.0)}


async def film(names):
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--allow-file-access-from-files"])
        pg = await b.new_page(viewport={"width": 1080, "height": 1920})
        await pg.goto("file:///tmp/reel/reel.html")
        await pg.evaluate("window.ready")
        for name in names:
            a, z = SCENES[name]
            tmp, out = f"/tmp/reel/{name}.tmp.mp4", f"/tmp/reel/{name}.mp4"
            ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(FPS), tmp], stdin=subprocess.PIPE)
            for i in range(round(a * FPS), round(z * FPS)):
                await pg.evaluate(f"render({i / FPS})")
                ff.stdin.write(await pg.screenshot(type="jpeg", quality=92))
            ff.stdin.close()
            if ff.wait() == 0:
                os.replace(tmp, out)
                print("done", name, flush=True)
            else:
                print("FAILED", name, flush=True)
        await b.close()


asyncio.run(film(sys.argv[1:]))
