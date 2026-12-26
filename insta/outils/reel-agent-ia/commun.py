import re, os, json, time, base64, asyncio
import pathlib
# polices des deux sites, servies en local (Google Fonts n'est pas joignable depuis l'atelier) :
#   npm i @fontsource/cormorant-garamond @fontsource/dm-sans @fontsource/frank-ruhl-libre @fontsource/heebo @fontsource/montserrat @fontsource/inter @fontsource/manrope
FS=os.environ.get('FONTSOURCE', str(pathlib.Path(__file__).resolve().parent/'node_modules/@fontsource'))
SLUG={'Cormorant Garamond':'cormorant-garamond','DM Sans':'dm-sans','Frank Ruhl Libre':'frank-ruhl-libre','Heebo':'heebo','Montserrat':'montserrat','Inter':'inter','Manrope':'manrope'}
def font_css(url):
    """Rebuild the Google Fonts stylesheet from local fontsource files."""
    from urllib.parse import urlparse, parse_qsl
    out=[]
    for k,v in parse_qsl(urlparse(url).query):
        if k!='family': continue
        name,_,spec=v.partition(':')
        slug=SLUG.get(name)
        if not slug: continue
        faces=[]
        if '@' in spec:
            axes,vals=spec.split('@')
            for item in vals.split(';'):
                parts=item.split(',')
                if axes=='ital,wght': faces.append((parts[1], parts[0]=='1'))
                else: faces.append((parts[0], False))
        else: faces=[('400',False)]
        for w,it in faces:
            f=f'{FS}/{slug}/{w}{"-italic" if it else ""}.css'
            if not os.path.exists(f): continue
            css=open(f).read()
            css=re.sub(r"url\(\./files/([^)]+)\)", lambda m: f"url(https://fonts.gstatic.com/local/{slug}/{m.group(1)})", css)
            out.append(css)
    return '\n'.join(out)
async def route_fonts(ctx):
    async def css(route):
        await route.fulfill(status=200, content_type='text/css', body=font_css(route.request.url), headers={'access-control-allow-origin':'*'})
    async def file(route):
        m=re.search(r'/local/([^/]+)/([^/?]+)', route.request.url)
        p=f'{FS}/{m.group(1)}/files/{m.group(2)}' if m else ''
        if m and os.path.exists(p):
            await route.fulfill(status=200, content_type='font/woff2' if p.endswith('woff2') else 'font/woff', body=open(p,'rb').read(), headers={'access-control-allow-origin':'*'})
        else: await route.abort()
    await ctx.route('https://fonts.googleapis.com/**', css)
    await ctx.route('https://fonts.gstatic.com/**', file)
UA='Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
async def new_ctx(b, h=760, dsf=2):
    ctx=await b.new_context(viewport={'width':390,'height':h},device_scale_factor=dsf,is_mobile=True,has_touch=True,locale='fr-FR',timezone_id='Asia/Jerusalem',user_agent=UA)
    await route_fonts(ctx)
    return ctx

import re as _re
async def new_ctx2(b, h=712):
    """780 px wide surface laid out as a 390 px phone (meta viewport forced), so the screencast is 2x."""
    ctx=await b.new_context(viewport={'width':780,'height':h*2},device_scale_factor=1,is_mobile=True,has_touch=True,locale='fr-FR',timezone_id='Asia/Jerusalem',user_agent=UA)
    await route_fonts(ctx)
    async def doc(route):
        if route.request.resource_type!='document': return await route.continue_()
        resp=await route.fetch()
        body=await resp.text()
        body2=_re.sub(r'(<meta[^>]*name="viewport"[^>]*content=")[^"]*(")', r'\1width=390\2', body, count=1)
        await route.fulfill(response=resp, body=body2)
    await ctx.add_init_script("(()=>{const fix=()=>{document.querySelectorAll('meta[name=viewport]').forEach(m=>{if(m.content!=='width=390')m.content='width=390'})};new MutationObserver(fix).observe(document,{subtree:true,childList:true,attributes:true,attributeFilter:['content']});fix();})()")
    await ctx.route(_re.compile(r'https://(madebyld\.studio|lemeraude-paris\.com|haimvicotransport\.com)/.*'), doc)
    return ctx
