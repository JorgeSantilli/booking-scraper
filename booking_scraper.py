"""
Booking.com Scraper - Extrae datos de hoteles y tarifas
Usage:
    python booking_scraper.py "https://www.booking.com/hotel/ar/el-portal-plaza-suites.es.html"
    python booking_scraper.py --checkin 2026-04-21 --checkout 2026-04-23 "URL_DEL_HOTEL"
"""

import asyncio
import argparse
import re
import json
from datetime import datetime, timedelta
from typing import Optional
from playwright.async_api import async_playwright


class BookingScraper:
    def __init__(self, headless: bool = False):
        self.headless = headless
        self.browser = None
        self.page = None
        self.context = None

    async def start(self):
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=self.headless,
            args=[
                "--disable-blink-features=AutomationControlled",
                "--disable-dev-shm-usage",
                "--no-sandbox",
            ],
        )
        self.context = await self.browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        )
        self.page = await self.context.new_page()
        return self

    async def close(self):
        if self.browser:
            await self.browser.close()

    def _extract_price(self, text: str) -> Optional[float]:
        if not text:
            return None
        cleaned = re.sub(r"[^0-9]", "", text)
        return float(cleaned) if cleaned else None

    async def get_hotel_data(
        self,
        url: str,
        checkin: Optional[str] = None,
        checkout: Optional[str] = None,
        days: int = 3,
    ) -> dict:

        hotel = {
            "url": url,
            "name": None,
            "type": "Hotel",
            "stars": None,
            "rating": None,
            "ratingLabel": None,
            "reviews": None,
            "checkIn": None,
            "checkOut": None,
            "address": {},
            "location": {},
            "description": None,
            "image": None,
            "price": None,
            "currency": "ARS",
            "tarifas": {},
        }

        print(f"Cargando datos del hotel...")

        # Datos basicos - esperar mas tiempo
        await self.page.goto(url, wait_until="networkidle", timeout=30000)
        await asyncio.sleep(6)

        html = await self.page.content()

        # Extraer todos los datos del hotel con JS
        hotel_data = await self.page.evaluate("""() => {
            const data = {};
            
            // Nombre
            const nameEl = document.querySelector('h2.pp-header__title');
            if (nameEl) data.name = nameEl.textContent.trim();
            
            // Rating - buscar en el componente de review score
            const reviewComponent = document.querySelector('[data-testid="review-score-right-component"]');
            if (reviewComponent) {
                const scoreEl = reviewComponent.querySelector('.dff2e52086');
                if (scoreEl) {
                    const scoreText = scoreEl.textContent.replace(',', '.');
                    data.rating = parseFloat(scoreText);
                }
                // Label (Fabuloso, etc)
                const labels = reviewComponent.querySelectorAll('.bc946a29db');
                if (labels.length > 1) {
                    data.ratingLabel = labels[1].textContent.trim();
                }
                // Reviews count
                const reviewCountEl = reviewComponent.querySelector('.eaa8455879');
                if (reviewCountEl) {
                    const match = reviewCountEl.textContent.match(/(\\d+)\\s*comentarios/);
                    if (match) data.reviews = parseInt(match[1]);
                }
            }
            
            // Estrellas
            const starsEl = document.querySelector('[data-testid="stars"]');
            if (starsEl) {
                data.stars = starsEl.querySelectorAll('svg').length;
            }
            
            // Check-in/out
            const cinEl = document.querySelector('[data-testid="check-in"]');
            if (cinEl) data.checkIn = cinEl.textContent.trim();
            
            const coutEl = document.querySelector('[data-testid="check-out"]');
            if (coutEl) data.checkOut = coutEl.textContent.trim();
            
            // Address
            const addrEl = document.querySelector('[data-testid="address"]');
            if (addrEl) data.address = { full: addrEl.textContent.trim() };
            
            // Location - buscar en scripts JSON
            const scripts = document.querySelectorAll('script');
            for (const script of scripts) {
                if (script.textContent.includes('latitude')) {
                    const latMatch = script.textContent.match(/"latitude"\\s*:\\s*"([^"]+)"/);
                    const lngMatch = script.textContent.match(/"longitude"\\s*:\\s*"([^"]+)"/);
                    if (latMatch && lngMatch) {
                        data.location = { lat: latMatch[1], lng: lngMatch[1] };
                        break;
                    }
                }
            }
            
            // Description
            const descEl = document.querySelector('.hp-description');
            if (descEl) {
                data.description = descEl.textContent.trim();
            }
            
            // Imagen principal - buscar en la galería
            const galleryImg = document.querySelector('[data-testid="hero-image-container"] img');
            if (galleryImg) {
                data.image = galleryImg.src;
            }
            
            return data;
        }""")

        # Aplicar datos extraidos
        if hotel_data.get("name"):
            hotel["name"] = hotel_data["name"]
        if hotel_data.get("rating"):
            hotel["rating"] = hotel_data["rating"]
        if hotel_data.get("ratingLabel"):
            hotel["ratingLabel"] = hotel_data["ratingLabel"]
        if hotel_data.get("reviews"):
            hotel["reviews"] = hotel_data["reviews"]
        if hotel_data.get("stars"):
            hotel["stars"] = hotel_data["stars"]
        if hotel_data.get("checkIn"):
            hotel["checkIn"] = hotel_data["checkIn"]
        if hotel_data.get("checkOut"):
            hotel["checkOut"] = hotel_data["checkOut"]
        if hotel_data.get("address"):
            hotel["address"] = hotel_data["address"]
        if hotel_data.get("location"):
            hotel["location"] = hotel_data["location"]
        if hotel_data.get("description"):
            hotel["description"] = hotel_data["description"]
        if hotel_data.get("image"):
            hotel["image"] = hotel_data["image"]

        print(f"  Hotel: {hotel['name']}")
        print(f"  Rating: {hotel.get('rating')} ({hotel.get('ratingLabel')})")
        print(f"  Reviews: {hotel.get('reviews')}")

        # Tarifas
        if checkin and checkout:
            # Generar lista de dias individuales entre checkin y checkout
            start_date = datetime.strptime(checkin, "%Y-%m-%d")
            end_date = datetime.strptime(checkout, "%Y-%m-%d")
            dates = []
            current = start_date
            while current < end_date:
                next_day = current + timedelta(days=1)
                dates.append(
                    (current.strftime("%Y-%m-%d"), next_day.strftime("%Y-%m-%d"))
                )
                current = next_day
        else:
            start = datetime.now()
            dates = []
            for i in range(days):
                c = start + timedelta(days=i)
                co = start + timedelta(days=i + 1)
                dates.append((c.strftime("%Y-%m-%d"), co.strftime("%Y-%m-%d")))

        for fecha_inicio, fecha_fin in dates:
            print(f"Extrayendo tarifas {fecha_inicio} -> {fecha_fin}...")

            search_url = f"{url.rstrip('?').rstrip('&')}?checkin={fecha_inicio}&checkout={fecha_fin}"
            await self.page.goto(search_url, wait_until="networkidle", timeout=30000)
            await asyncio.sleep(6)

            rooms = []

            # Debug: guardar HTML
            if False:
                html = await self.page.content()
                with open(f"debug_{fecha_inicio}.html", "w", encoding="utf-8") as f:
                    f.write(html)

            rooms = []

            try:
                # Enable console logging in page
                self.page.on("console", lambda msg: print(f"  [PAGE] {msg.text}"))

                rooms_data = await self.page.evaluate("""() => {
                    const rooms = [];
                    
                    // Find all room rows - using data attributes and class patterns
                    const rows = document.querySelectorAll('.js-rt-block-row[data-block-id]');
                    console.log('Room rows found:', rows.length);
                    
                    rows.forEach((row) => {
                        // Room type name - look in the link or the row
                        const roomLink = row.querySelector('.hprt-roomtype-link');
                        let roomType = null;
                        if (roomLink) {
                            roomType = roomLink.textContent.trim();
                        }
                        
                        // Alternative: look for room name in data attributes
                        if (!roomType) {
                            const nameLink = row.querySelector('[data-room-name]');
                            if (nameLink) {
                                roomType = nameLink.getAttribute('data-room-name');
                            }
                        }
                        
                        // Price - look in the price cell
                        const priceCell = row.querySelector('.hprt-table-cell-price');
                        let price = null;
                        if (priceCell) {
                            const priceSpan = priceCell.querySelector('.prco-valign-middle-helper');
                            if (priceSpan) {
                                const priceText = priceSpan.textContent;
                                const clean = priceText.replace('$','').replace(/[.,]/g, '').trim();
                                price = parseFloat(clean);
                            }
                        }
                        
                        // Fallback: look for any price element
                        if (!price) {
                            const anyPrice = row.querySelector('.bui-price-display__value, [class*="price"]');
                            if (anyPrice) {
                                const priceText = anyPrice.textContent;
                                const match = priceText.replace(/[^\d]/g, '');
                                if (match) price = parseFloat(match);
                            }
                        }
                        
                        console.log('Found:', roomType, 'Price:', price);
                        if (roomType && price) {
                            rooms.push({roomType, price});
                        }
                    });
                    return rooms;
                }""")
                rooms = rooms_data
            except Exception as e:
                print(f"  Error extracción JS: {e}")

            if not rooms:
                try:
                    html = await self.page.content()
                    match = re.search(
                        r"b_rooms_available_and_soldout\s*:\s*(\[.*?\]);",
                        html,
                        re.DOTALL,
                    )
                    if match:
                        room_json = match.group(1)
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
                    print(f"  Error JSON fallback: {e}")

            hotel["tarifas"][fecha_inicio] = rooms
            print(f"  Habitaciones: {len(rooms)}")

        return hotel


async def main():
    parser = argparse.ArgumentParser(description="Booking.com Scraper")
    parser.add_argument("url", help="URL del hotel en booking.com")
    parser.add_argument("--checkin", help="Fecha check-in (YYYY-MM-DD)")
    parser.add_argument("--checkout", help="Fecha checkout (YYYY-MM-DD)")
    parser.add_argument(
        "--days", type=int, default=3, help="Dias a scrapear (default: 3)"
    )
    parser.add_argument("--headless", action="store_true", default=True)
    parser.add_argument("--visible", action="store_true", help="Mostrar navegador")
    parser.add_argument("--output", "-o", help="Archivo de salida (JSON)")

    args = parser.parse_args()

    scraper = BookingScraper(headless=not args.visible)
    await scraper.start()

    try:
        data = await scraper.get_hotel_data(
            url=args.url, checkin=args.checkin, checkout=args.checkout, days=args.days
        )

        output = json.dumps(data, indent=2, ensure_ascii=False)

        if args.output:
            with open(args.output, "w", encoding="utf-8") as f:
                f.write(output)
            print(f"\nDatos guardados en {args.output}")
        else:
            print(output)
    finally:
        await scraper.close()


if __name__ == "__main__":
    asyncio.run(main())
