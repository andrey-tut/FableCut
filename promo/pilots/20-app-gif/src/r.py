import asyncio,sys
from playwright.async_api import async_playwright
G='/private/tmp/claude-501/s/863625599636/scratchpad/gif'; out=sys.argv[1]; FPS=25
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/Users/mac/Library/Caches/ms-playwright/chromium_headless_shell-1260/chrome-headless-shell-mac-arm64/chrome-headless-shell')
        async def w(k,n):
            pg=await b.new_page(viewport={'width':1080,'height':1350}); await pg.goto(f'file://{G}/a.html'); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(500)
            N=round(await pg.evaluate('T')*FPS)
            for i in range(k,N,n):
                await pg.evaluate(f'seek({i/FPS})'); await pg.screenshot(path=f'{G}/{out}/{i:04d}.jpg',type='jpeg',quality=94)
            return N
        print(await asyncio.gather(*[w(k,4) for k in range(4)])); await b.close()
asyncio.run(main())
