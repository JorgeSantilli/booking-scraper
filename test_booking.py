import asyncio
import re
import json
from playwright.async_api import async_playwright


async def scrape():
    base_url = "https://www.booking.com/hotel/ar/el-portal-plaza-suites.es.html"

    async with async_playwright() as p:
        browser = await p.chromium.launch(
            headless=False, args=["--disable-blink-features=AutomationControlled"]
        )
        page = await browser.new_page()

        # Datos base
        await page.goto(base_url, wait_until="networkidle", timeout=20000)
        await asyncio.sleep(3)

        content = await page.content()

        hotel = {
            "url": base_url,
            "name": "Portal Plaza Suites",
            "type": "Hotel",
            "currency": "ARS",
        }

        try:
            hotel["name"] = await page.locator("h2.pp-header__title").text_content(
                timeout=2000
            )
        except:
            pass

        try:
            hotel["rating"] = float(
                await page.locator(".bui-review-score__score").text_content(
                    timeout=2000
                )
            )
        except:
            pass

        lat = re.search(r'"latitude"\s*:\s*"([^"]+)"', content)
        lng = re.search(r'"longitude"\s*:\s*"([^"]+)"', content)
        if lat and lng:
            hotel["location"] = {"lat": lat.group(1), "lng": lng.group(1)}

        # Tarifas
        tarifas = {}

        for fecha_inicio, fecha_fin in [
            ("2026-04-21", "2026-04-22"),
            ("2026-04-22", "2026-04-23"),
            ("2026-04-23", "2026-04-24"),
        ]:
            url = f"{base_url}?checkin={fecha_inicio}&checkout={fecha_fin}"
            print(f"Scraping {fecha_inicio}...")
            await page.goto(url, wait_until="networkidle", timeout=20000)
            await asyncio.sleep(5)

            # Obtener contenido
            html = await page.content()

            rooms = []

            # Buscar usando evaluacion con selector correcto
            try:
                rooms_data = await page.evaluate("""() => {
                    const rooms = [];
                    const table = document.querySelector('#maxotelRoomArea table');
                    if (!table) return rooms;
                    
                    const rows = table.querySelectorAll('tbody tr');
                    rows.forEach(row => {
                        const roomLink = row.querySelector('th a');
                        const roomType = roomLink ? roomLink.textContent.trim().split('\\n')[0] : null;
                        
                        // Precio en la tercera columna
                        const priceCell = row.querySelector('td:nth-child(3)');
                        let price = null;
                        if (priceCell) {
                            const priceSpan = priceCell.querySelector('.prco-valign-middle-helper');
                            if (priceSpan) {
                                const priceText = priceSpan.textContent;
                                const clean = priceText.replace('$','').replace(/[.,]/g, '').trim();
                                price = parseFloat(clean);
                            }
                        }
                        
                        if (roomType && price) {
                            rooms.push({roomType, price});
                        }
                    });
                    return rooms;
                }""")
                rooms = rooms_data
            except Exception as e:
                print(f"  Error: {e}")

            # Si no funciona, buscar en JSON embebido
            if not rooms:
                print("  Intentando con JSON embebido...")
                try:
                    # Buscar el JSON con datos de habitaciones
                    match = re.search(
                        r"b_rooms_available_and_soldout\s*:\s*(\[.*?\]);",
                        html,
                        re.DOTALL,
                    )
                    if match:
                        room_json = match.group(1)
                        # Extraer nombres y precios
                        names = re.findall(
                            r'"b_roomtype_name"\s*:\s*"([^"]+)"', room_json
                        )
                        prices = re.findall(
                            r'"b_price"\s*:\s*"[\$\s]*([\d\.]+)"', room_json
                        )

                        for i, name in enumerate(names):
                            if i < len(prices):
                                try:
                                    price = float(prices[i].replace(".", ""))
                                    rooms.append({"roomType": name, "price": price})
                                except:
                                    pass
                except Exception as e:
                    print(f"  Error JSON: {e}")

            tarifas[fecha_inicio] = rooms
            print(f"  Resultado: {rooms}")

        hotel["tarifas"] = tarifas
        print("\n" + json.dumps(hotel, indent=2, ensure_ascii=False))
        await browser.close()


if __name__ == "__main__":
    asyncio.run(scrape())
