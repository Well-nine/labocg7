# Проверка сайта в Chromium и снимки экрана для отчёта.
# pip install playwright; playwright install chromium; mkdir screens; python screenshots.py
# Для проверки опубликованного сайта замените URL на его адрес.
import asyncio, json
from playwright.async_api import async_playwright
URL="file://" + __import__("os").path.abspath("../index.html") + ""
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch()
        res={}
        for name,w,h,mob in [("desktop",1280,800,False),("tablet",768,1024,False),("mobile",375,812,True)]:
            ctx=await b.new_context(viewport={"width":w,"height":h},device_scale_factor=1,is_mobile=mob,has_touch=mob)
            pg=await ctx.new_page()
            errs=[]; pg.on("console",lambda m,e=errs:e.append(m.text) if m.type=="error" else None); pg.on("pageerror",lambda e,l=errs:l.append(str(e)))
            await pg.goto(URL); await pg.wait_for_timeout(400)
            sw=await pg.evaluate("document.documentElement.scrollWidth")
            res[name]={"scrollWidth":sw,"viewport":w,"horizontal_overflow":sw>w,"errors":errs}
            await pg.screenshot(path=f"screens/{name}_top.png")
            await pg.screenshot(path=f"screens/{name}_full.png",full_page=True)
            if name=="mobile":
                await pg.click(".burger"); await pg.wait_for_timeout(400)
                await pg.screenshot(path="screens/mobile_menu.png")
                res[name]["menu_open"]=await pg.evaluate("document.getElementById('menu').classList.contains('open')")
                await pg.click('#menu a[href="#contacts"]'); await pg.wait_for_timeout(1200)
                res[name]["menu_closed_after_click"]=not await pg.evaluate("document.getElementById('menu').classList.contains('open')")
                res[name]["scrolled_to_contacts"]=await pg.evaluate("Math.abs(document.getElementById('contacts').getBoundingClientRect().top)<120")
            if name=="desktop":
                # плавная прокрутка: после клика раздел должен оказаться под шапкой
                await pg.click('nav a[href="#portfolio"]'); await pg.wait_for_timeout(1200)
                res[name]["portfolio_top"]=await pg.evaluate("Math.round(document.getElementById('portfolio').getBoundingClientRect().top)")
                res[name]["scroll_behavior"]=await pg.evaluate("getComputedStyle(document.documentElement).scrollBehavior")
                cols=await pg.evaluate("getComputedStyle(document.querySelector('.gallery')).gridTemplateColumns.split(' ').length")
                res[name]["gallery_columns"]=cols
                # форма: пустая отправка, email без @, корректные данные
                await pg.click('nav a[href="#contacts"]'); await pg.wait_for_timeout(900)
                await pg.click('#contact-form button'); 
                res[name]["empty_errors"]=await pg.evaluate("[...document.querySelectorAll('.err')].map(e=>e.textContent)")
                await pg.fill("#name","Иван"); await pg.fill("#email","ivan.mail.ru"); await pg.fill("#message","Здравствуйте, нужен сайт")
                await pg.click('#contact-form button')
                res[name]["no_at_error"]=await pg.evaluate("document.querySelector('[data-for=email]').textContent")
                await pg.screenshot(path="screens/desktop_form_error.png")
                await pg.fill("#email","ivan@mail.ru")
                # перехватываем переход на mailto
                await pg.evaluate("window.__nav=null")
                await pg.click('#contact-form button'); await pg.wait_for_timeout(300)
                res[name]["success_visible"]=await pg.evaluate("!document.getElementById('form-ok').hidden")
                res[name]["tel_href"]=await pg.get_attribute('footer a[href^="tel:"]',"href")
                res[name]["mail_href"]=await pg.get_attribute('footer a[href^="mailto:"]',"href")
                res[name]["social_count"]=await pg.evaluate("document.querySelectorAll('.social a').length")
                res[name]["text_chars"]=await pg.evaluate("[...document.querySelectorAll('.hero p,.prose p')].map(p=>p.textContent).join('').length")
                res[name]["photo_src"]=await pg.evaluate("document.querySelector('.photo img').currentSrc.split('/').pop()")
            await ctx.close()
        await b.close()
        print(json.dumps(res,ensure_ascii=False,indent=1))
asyncio.run(main())
