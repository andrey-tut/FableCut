import asyncio,sys
from playwright.async_api import async_playwright
G='/private/tmp/claude-501/s/863625599636/scratchpad/gif'; out,kind=sys.argv[1:3]; FPS=25
H=1920 if kind=='story' else 1350
CSS='''html,body{height:%dpx!important}
#bar{top:250px!important}.h{top:300px!important}.ph{top:830px!important;height:1100px!important}#end .h{top:330px!important}#btn{bottom:auto!important;top:1290px!important}'''%H if kind=='story' else ''
BTN='Тисніть на посилання 👇' if kind=='story' else 'Посилання в описі 👇'
JS='''([css,btn])=>{const s=document.createElement('style');s.textContent=css;document.head.append(s);const b=document.getElementById('btn');b.textContent=btn;b.style.left='110px';b.style.right='110px';
for(const d of document.querySelectorAll('.d')) if(d.textContent.includes('REMA')) d.textContent='REMA 1000 · ціна цього тижня'; }'''
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/Users/mac/Library/Caches/ms-playwright/chromium_headless_shell-1260/chrome-headless-shell-mac-arm64/chrome-headless-shell')
        async def w(k,n):
            pg=await b.new_page(viewport={'width':1080,'height':H}); await pg.goto(f'file://{G}/a.html'); await pg.evaluate(JS,[CSS,BTN]); await pg.evaluate('document.fonts.ready'); await pg.wait_for_timeout(500)
            N=round(await pg.evaluate('T')*FPS)
            for i in range(k,N,n):
                await pg.evaluate(f'seek({i/FPS})'); await pg.screenshot(path=f'{G}/{out}/{i:04d}.jpg',type='jpeg',quality=94)
            return N
        print(kind, await asyncio.gather(*[w(k,4) for k in range(4)])); await b.close()
asyncio.run(main())
