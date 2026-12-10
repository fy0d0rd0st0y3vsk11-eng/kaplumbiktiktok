import asyncio
import json
import random
import time
import os
from datetime import datetime
from playwright.async_api import async_playwright

def load_config():
    with open("config.json", "r", encoding="utf-8") as f:
        return json.load(f)

async def send_tt_message():
    config = load_config()
    group_name = config.get("group_name")
    targets = config.get("targets", [])
    
    print(f"[{datetime.now().strftime('%H:%M')}] Bot uyandı. Hedef: {group_name}")

    async with async_playwright() as p:
        # Bulutta tarayıcıyı headless (gizli) başlatıyoruz
        browser = await p.chromium.launch(headless=True)
        
        # Eğer cookies.json varsa onunla aç, yoksa boş aç
        if os.path.exists("cookies.json"):
            context = await browser.new_context(storage_state="cookies.json", viewport={"width": 1280, "height": 800})
        else:
            context = await browser.new_context(viewport={"width": 1280, "height": 800})
        
        page = await context.new_page()
        await page.goto("https://www.tiktok.com/messages", wait_until="domcontentloaded")
        await page.wait_for_timeout(3000)

        # Giriş yapılmamışsa hata ver ve dur (Bulutta elle giriş yapamayız)
        if "login" in page.url or await page.locator('text="Log in"').count() > 0:
            print("❌ HATA: Çerezler geçersiz veya süresi dolmuş. Lütfen bilgisayarında giriş yapıp cookies.json'u yenile.")
            await browser.close()
            return

        try:
            print(f"[*] '{group_name}' grubu aranıyor...")
            await page.wait_for_selector('[data-e2e="dm-conversation-list"]', timeout=15000)
            
            chat_item = page.locator(f'text="{group_name}"').first
            await chat_item.click()
            await page.wait_for_timeout(2000)

            msg_box = page.locator('[data-e2e="dm-message-input"] [contenteditable="true"]').first
            if not await msg_box.is_visible():
                msg_box = page.locator('div[contenteditable="true"]').first

            await msg_box.click()
            await page.wait_for_timeout(500)

            for target in targets:
                tag = target["tag"]
                text = target["text"]
                print(f"[*] Etiketleniyor: {tag} -> {text}")
                
                await msg_box.type(tag, delay=random.randint(50, 100))
                await page.wait_for_timeout(1500)
                await page.keyboard.press("Enter")
                await page.wait_for_timeout(500)
                await msg_box.type(f" {text} ", delay=random.randint(30, 80))
                await page.wait_for_timeout(500)

            print("[*] Mesaj gönderiliyor...")
            await page.keyboard.press("Enter")
            print("✅ Linç operasyonu başarıyla tamamlandı!")
            await page.wait_for_timeout(3000)

        except Exception as e:
            print(f"❌ HATA: {e}")
            await page.wait_for_timeout(5000)

        await browser.close()

def schedule_bot():
    config = load_config()
    target_time = config.get("send_time", "20:30")
    print(f"Bot kuruldu. Her gün saat {target_time}'da çalışacak.")
    
    while True:
        now = datetime.now().strftime("%H:%M")
        if now == target_time:
            asyncio.run(send_tt_message())
            print("İşlem bitti. Bir sonraki günü bekliyor...")
            time.sleep(60)
        time.sleep(10)

if __name__ == "__main__":
    schedule_bot() 
