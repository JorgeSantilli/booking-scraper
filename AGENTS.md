# AGENTS.md - Booking Scraper

## Descripción del Proyecto

Scraper de booking.com para extraer datos de hoteles, disponibilidad y precios. 
Similar a Apify Voyager Booking Scraper.

**Stack**: Python 3.11+, Playwright, XDriver, asyncio.

---

## Estado del Proyecto (Enero 2026)

### ✅ Funciona
- Extracción de datos del hotel (nombre, rating, reviews, descripción)
- Extracción de tarifas por habitación por día
- Navegación entre múltiples fechas
- Páginas de detalles de hotel (`/hotel/ar/...`)

### ❌ No Funciona
- Modo headless (Booking detecta headless Chrome)
- Páginas de búsqueda (`searchresults.es.html`)
- Algunos datos: stars, check-in/out, address, location, image

---

## Comandos de Build, Lint y Test

### Entorno virtual
```bash
# Crear y activar entorno virtual
python -m venv venv
# Windows: venv\Scripts\activate
# Linux/Mac: source venv/bin/activate

# Instalar dependencias
pip install -r requirements.txt
```

### Ejecutar scraper (desarrollo)
```bash
# Scraper principal - OBLIGATORIO --visible
python booking_scraper.py "URL_HOTEL" --visible

# Con fechas específicas
python booking_scraper.py "URL" --checkin 2026-04-21 --checkout 2026-04-23 --visible

# Sin fechas (próximos 3 días)
python booking_scraper.py "URL" --days 3 --visible
```

---

## Análisis de Riesgos

### 🔴 Riesgos Altos

| Riesgo | Probabilidad | Impacto |
|--------|--------------|---------|
| **Cambios en HTML de Booking** | Alta | Crítico |
| **Selectores CSS dinámicos** | Alta | Crítico |
| **Bloqueo por IP (rate limiting)** | Media | Alto |
| **Detección de XDriver** | Media | Alto |

### 🟠 Riesgos Medios

| Riesgo | Probabilidad | Impacto |
|--------|--------------|---------|
| Cambios en estructura de room data | Media | Medio |
| CAPTCHA adicional | Baja | Alto |
| Cambio en JSON embebido | Media | Medio |

### Selectores en Riesgo

```javascript
// Estos pueden romper con actualizaciones de Booking
'.dff2e52086'      // Rating score
'.bc946a29db'      // Rating label
'.eaa8455879'      // Review count
'.js-rt-block-row[data-block-id]'  // Room rows
'.prco-valign-middle-helper'  // Price
```

---

## Recomendaciones para Producción

1. **Monitoreo activo** - Revisar semanalmente que funcione
2. **Fallback selectors** - Tener selectores alternativos listos
3. **Múltiples métodos** - JSON embebido como backup
4. **Logging detallado** - Para diagnosticar cuando falle
5. **Evitar abusos** - No hacer muchas requests en poco tiempo

---

## Estructura de Proyecto

```
booking-scraper/
├── booking_scraper.py      # Scraper principal
├── test_booking.py         # Tests/experimentos
├── README.md              # Documentación completa
├── AGENTS.md              # Este archivo
├── requirements.txt       # Dependencias Python
├── xdriver-temp/          # XDriver instalado
├── debug_*.html           # HTMLs guardados para debug
└── venv/                  # Entorno virtual
```

---

## Convenciones de Código

### Imports

**Orden correcto**:
1. Librerías estándar (`os`, `sys`, `datetime`, `typing`, `re`, `json`, etc.)
2. Librerías de terceros (`playwright`, `bs4`, `pydantic`, etc.)
3. Imports del proyecto

### Type Hints

Usar type hints en todas las funciones:

```python
async def scrape_hotel(url: str) -> dict:
    ...
```

### Errores

```python
class BookingScraperError(Exception):
    pass

class ScraperError(BookingScraperError):
    pass

class ParseError(BookingScraperError):
    pass
```

---

## Reglas Importantes

1. **Respetar robots.txt y ToS de booking.com** - no abusar del scraper
2. **Rate limiting** - mínimo 2-3 segundos entre requests
3. **Siempre usar --visible** - headless no funciona
4. **Usar type hints** - todo código nuevo debe tener anotaciones de tipos
5. **Documentar APIs** - usar docstrings en funciones públicas
6. **Manejar errores apropiadamente** - no usar `except: pass`
7. **Seguridad** - nunca commitear credenciales, usar `.env`
8. **User-Agent** - XDriver maneja esto automáticamente

---

## Notas de Scraping

- Booking.com puede bloquear IPs que hagan demasiadas requests
- Usar proxies si es necesario para producción
- La estructura HTML cambia frecuentemente - hacer código robusto
- XDriver es necesario para evadir AWS WAF
- Siempre ejecutar en modo headed (--visible)