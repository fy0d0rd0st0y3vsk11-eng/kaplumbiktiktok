import asyncio
import json
import random
import time
from datetime import datetime
from playwright.async_api import async_playwright

def load_config():
    with open("config.json", "r", encoding="utf-8") as f:
        return json.load(f)

async def send_tt_message():
    config = load_config()
    group_name = config.get("group_name")
    targets = config.get("targets", [])
    headless_mode = config.get("headless", False)

    print(f"[{datetime.now().strftime('%H:%M')}] Bot uyandı. Hedef: {group_name}")

    async with async_playwright() as p:
        context = await p.chromium.launch_persistent_context(
            user_data_dir="./user_data",
            headless=headless_mode,
            viewport={"width": 1280, "height": 800}
        )
        
        page = await context.new_page()
        await page.goto("https://www.tiktok.com/messages", wait_until="domcontentloaded")
        
        if "login" in page.url:
            print("⚠️ GİRİŞ YAPILMAMIŞ! Lütfen açılan tarayıcıdan TikTok hesabına giriş yap.")
            if not headless_mode:
                input("Girişi tamamlayınca buraya bas: ")
            await page.goto("https://www.tiktok.com/messages", wait_until="domcontentloaded")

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

            # Linç listesini tek tek yazdırıyoruz
            for target in targets:
                tag = target["tag"]
                text = target["text"]
                print(f"[*] Etiketleniyor: {tag} -> {text}")
                
                # Etiketi yaz
                await msg_box.type(tag, delay=random.randint(50, 100))
                await page.wait_for_timeout(1500) # TikTok öneri listesini açsın
                
                # Etiketi onayla (Enter)
                await page.keyboard.press("Enter")
                await page.wait_for_timeout(500)
                
                # Arkasından lafı sık
                await msg_box.type(f" {text} ", delay=random.randint(30, 80))
                await page.wait_for_timeout(500)

            # Hepsini tek mesaj olarak sal
            print("[*] Mesaj gönderiliyor...")
            await page.keyboard.press("Enter")
            print("✅ Linç operasyonu başarıyla tamamlandı!")
            await page.wait_for_timeout(3000)

        except Exception as e:
            print(f"❌ HATA: {e}")
            await page.wait_for_timeout(5000)

        await context.close()

def schedule_bot():
    config = load_config()
    target_time = config.get("send_time", "20:30")
    print(f"Bot kuruldu. Her gün saat {target_time}'da çalışacak. Kapatmak için CTRL+C.")
    
    while True:
        now = datetime.now().strftime("%H:%M")
        if now == target_time:
            asyncio.run(send_tt_message())
            print("İşlem bitti. Bir sonraki günü bekliyor...")
            time.sleep(60)
        time.sleep(10)

if __name__ == "__main__":
    asyncio.run(send_tt_message()) 
    # İlk test başarılı olursa üstteki satırı silip schedule_bot() satırını aç.
    # schedule_bot() 
