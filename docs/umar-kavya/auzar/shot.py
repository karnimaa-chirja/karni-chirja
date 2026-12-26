import sys,asyncio,glob,os
from playwright.async_api import async_playwright
async def go(ps):
    async with async_playwright() as p:
        b=await p.chromium.launch(); g=await b.new_page(viewport={'width':1240,'height':900})
        for f in ps:
            await g.goto('file://'+f); await g.wait_for_timeout(120)
            await g.screenshot(path=f[:-5]+'.jpg',type='jpeg',quality=82,full_page=True)
        await b.close()
asyncio.run(go(sys.argv[1:]))
