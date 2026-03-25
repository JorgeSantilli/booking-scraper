# Booking Scraper

Scraper gratuito para extraer datos de hoteles, disponibilidad y precios de booking.com. Alternativa de código abierto a servicios como Apify Voyager Booking Scraper.

> ⚠️ **Advertencia**: Este scraper debe usarse de manera responsable. Respeta los Términos de Servicio de booking.com y no abuses del servicio.

---

## Tabla de Contenidos

1. [Estado del Proyecto](#estado-del-proyecto)
2. [Qué Funciona](#qué-funciona)
3. [Qué NO Funciona](#qué-no-funciona)
4. [Requisitos](#requisitos)
5. [Instalación](#instalación)
6. [Uso](#uso)
7. [Ejemplos de Ejecución](#ejemplos-de-ejecución)
8. [Datos Extraídos](#datos-extraídos)
9. [Análisis de Riesgos](#análisis-de-riesgos)
10. [Recomendaciones para Producción](#recomendaciones-para-producción)
11. [Historial de Pruebas](#historial-de-pruebas)
12. [Licencia](#licencia)

---

## Estado del Proyecto

| Componente | Estado | Notas |
|------------|--------|-------|
| Extracción de datos del hotel | ✅ Funciona | Nombre, rating, reviews, descripción |
| Extracción de tarifas por habitación | ✅ Funciona | Por día, con tipos de habitación y precios |
| Extracción de lista de resultados de búsqueda | ❌ No implementado | Requiere desarrollo adicional |
| Modo headless | ⚠️ Parcial | Booking detecta headless Chrome |
| Modo headed (ventana visible) | ✅ Funciona | Con XDriver |

---

## Qué Funciona

### ✅ Hotel Details
- **Nombre del hotel** - Extraído correctamente
- **Rating/Puntuación** - 8.5 - 8.6 (funciona en diferentes hoteles)
- **Cantidad de reviews** - Extrae el conteo (ej: 650, 617)
- **Descripción** - Descripción completa del hotel
- **Label de rating** - "fabuloso", "muy bien", etc.

### ✅ Tarifas por Habitación
- Tipos de habitación (Doble Executive, Suite, Suite Senior, etc.)
- Precios por noche en ARS
- Extracción día a día para rangos de fechas múltiples

### ✅ Navegación
- Página carga correctamente con XDriver
- Navegación entre diferentes fechas funciona
- Extracción de múltiples páginas de tarifas

---

## Qué NO Funciona

### ❌ Modo Headless
- Booking.com detecta headless Chrome y bloquea solicitudes
- XDriver parchea Playwright pero no evade la detección de headless mode
- **Solución actual**: Usar `--visible` para ventana del navegador visible

### ❌ Páginas de Búsqueda (searchresults)
- El scraper está diseñado solo para páginas de detalles de hotel (`/hotel/ar/...`)
- Las URLs de búsqueda (`searchresults.es.html?ss=...`) no funcionan
- **Razón**: Estructura HTML completamente diferente

### ❌ Datos Faltantes
Algunos datos no se extraen correctamente:
- Estrellas del hotel (null)
- Horarios de check-in/check-out (null)
- Dirección completa ({})
- Ubicación/Geolocalización ({})
- Imagen principal (null)
- Precio generalizado (null)

---

## Requisitos

- Python 3.11+
- Windows (XDriver funciona mejor en Windows)
- Playwright instalado
- XDriver (parche anti-bot)
- Navegador Chromium/Chrome

---

## Instalación

```bash
# 1. Crear entorno virtual
python -m venv venv

# 2. Activar entorno (Windows)
venv\Scripts\activate

# 3. Instalar dependencias
pip install -r requirements.txt

# 4. Instalar Playwright
playwright install chromium

# 5. Activar XDriver (solo una vez)
x_driver activate

# 6. Instalar dependencias de XDriver
cd xdriver-temp
pip install -e .
cd ..
```

---

## Uso

```bash
python booking_scraper.py "URL_DEL_HOTEL" [OPCIONES]

# Ejemplo básico
python booking_scraper.py "https://www.booking.com/hotel/ar/el-portal-plaza-suites.es.html"

# Con fechas específicas
python booking_scraper.py "URL" --checkin 2026-04-15 --checkout 2026-04-18

# Con ventana visible (REQUERIDO)
python booking_scraper.py "URL" --visible

# Fechas sin parámetros (próximos 3 días)
python booking_scraper.py "URL" --days 3
```

### Opciones

| Opción | Descripción | Default |
|--------|-------------|---------|
| `--checkin` | Fecha de entrada (YYYY-MM-DD) | Hoy |
| `--checkout` | Fecha de salida (YYYY-MM-DD) | Mañana |
| `--days` | Número de días a scrape | 3 |
| `--visible` | Mostrar ventana del navegador | REQUIRED |
| `--output` | Archivo de salida JSON | stdout |

---

## Ejemplos de Ejecución

### Ejemplo 1: Portal Plaza Suites (Abril 21-23)

```bash
python booking_scraper.py "https://www.booking.com/hotel/ar/el-portal-plaza-suites.es.html" --checkin 2026-04-21 --checkout 2026-04-23 --visible
```

**Resultado**:
```json
{
  "name": "Portal Plaza Suites",
  "rating": 8.6,
  "ratingLabel": "Valoración: fabuloso",
  "reviews": 650,
  "tarifas": {
    "2026-04-21": [
      {"roomType": "Habitación Doble Executive", "price": 144636},
      {"roomType": "Suite", "price": 169790},
      {"roomType": "Suite Senior", "price": 214425}
    ],
    "2026-04-22": [
      {"roomType": "Habitación Doble Executive", "price": 144636},
      {"roomType": "Suite", "price": 169790}
    ]
  }
}
```

### Ejemplo 2: Villaggio Hotel Boutique (Abril 15-18)

```bash
python booking_scraper.py "https://www.booking.com/hotel/ar/villaggio-boutique.es.html" --checkin 2026-04-15 --checkout 2026-04-18 --visible
```

**Resultado**:
```json
{
  "name": "Villaggio Hotel Boutique",
  "rating": 8.5,
  "ratingLabel": "Valoración: muy bien",
  "reviews": 617,
  "tarifas": {
    "2026-04-15": [
      {"roomType": "Habitación Doble Clásica - 1 o 2 camas", "price": 174681},
      {"roomType": "Habitación Triple Básica", "price": 190053}
    ]
  }
}
```

### Ejemplo 3: Portal Plaza Suites (Abril 25-30)

```bash
python booking_scraper.py "https://www.booking.com/hotel/ar/el-portal-plaza-suites.es.html" --checkin 2026-04-25 --checkout 2026-04-30 --visible
```

**Resultado**: 5 días de tarifas extraídas correctamente.

---

## Datos Extraídos

### Estructura del JSON de Salida

```json
{
  "url": "string",
  "name": "string",
  "type": "Hotel",
  "stars": "null",
  "rating": 8.6,
  "ratingLabel": "string",
  "reviews": 650,
  "checkIn": "null",
  "checkOut": "null",
  "address": {},
  "location": {},
  "description": "string",
  "image": "null",
  "price": "null",
  "currency": "ARS",
  "tarifas": {
    "YYYY-MM-DD": [
      {"roomType": "string", "price": number}
    ]
  }
}
```

---

## Análisis de Riesgos

### 🔴 Riesgos Altos

| Riesgo | Probabilidad | Impacto | Descripción |
|--------|--------------|---------|-------------|
| Cambios en HTML de Booking | Alta | Crítico | Booking actualiza su UI frecuentemente |
| Selectores CSS dinámicos | Alta | Crítico | Las clases CSS usan hashes que cambian |
| Bloqueo por IP | Media | Alto | Rate limiting si se abusa |
| Detección de XDriver | Media | Alto | Si Booking detecta el parche |

### 🟠 Riesgos Medios

| Riesgo | Probabilidad | Impacto |
|--------|--------------|---------|
| Estructura de room data | Media | Medio |
| CAPTCHA adicional | Baja | Alto |
| JSON embebido | Media | Medio |

### 🟢 Riesgos Bajos

| Riesgo | Probabilidad | Impacto |
|--------|--------------|---------|
| UI de Rating/Reviews | Baja | Bajo |
| Descripción del hotel | Baja | Bajo |

### Selectores en Riesgo

```javascript
// Estos selectores pueden romper con actualizaciones de Booking
'.dff2e52086'           // Rating score (hash dinámico)
'.bc946a29db'           // Rating label (hash dinámico)
'.eaa8455879'           // Review count (hash dinámico)
'.js-rt-block-row[data-block-id]'  // Room rows
'.prco-valign-middle-helper'       // Price
```

---

## Recomendaciones para Producción

### 1. Monitoreo Activo
- Revisar semanalmente que el scraper funcione
- Crear alertas automáticas si falla la extracción

### 2. Selectores de Respaldo
- Mantener múltiples selectores alternativos para cada dato
- Implementar fallback automático si el selector principal falla

### 3. Múltiples Métodos de Extracción
- JS evaluation (principal)
- JSON embebido (backup)
- HTML parsing tradicional (último recurso)

### 4. Logging Detallado
- Guardar HTML de debug cuando falle
- Registrar qué selector falló
- Capturar screenshots en caso de error

### 5. Evitar Abusos
- No hacer más de 10-20 requests por hora
- Usar delay aleatorio entre requests (2-5 segundos)
- Respetar los términos de servicio

### 6. Preparación para Fallos
- Tener un script de emergencia manualmente
- Mantener documentación actualizada de selectores
- Considerar alternativas como Selenium o alternativas comerciales

### 7. Testing Continuo
- Ejecutar pruebas automatizadas regularmente
- Probar con diferentes hoteles
- Verificar que funcione después de actualizaciones de Booking

---

## Historial de Pruebas

| Fecha | Hotel | Fechas | Resultado |
|-------|-------|--------|-----------|
| 2026-04-21 | Portal Plaza Suites | Abr 21-23 | ✅ Éxito - 3 días |
| 2026-04-22 | Portal Plaza Suites | Abr 25-30 | ✅ Éxito - 5 días |
| 2026-04-25 | Villaggio Hotel Boutique | Abr 15-18 | ✅ Éxito |
| 2026-04-25 | Search Results | - | ❌ No implementado |

### Pruebas de Extravío (No Funcionan)

| Fecha | URL | Razón del Fallo |
|-------|-----|-----------------|
| 2026-04-25 | searchresults.es.html | Estructura diferente |
| 2026-04-21 | Sin --visible | Booking detecta headless |

---

## Notas Técnicas

### Cómo Funciona

1. **XDriver** patchea Playwright para evadir la detección de bots de AWS WAF
2. El scraper abre el navegador en modo headed (no headless)
3. Navega a la página del hotel y espera a que cargue el contenido dinámico
4. Extrae datos usando JavaScript evaluation desde la página
5. Navega a cada fecha individualmente para extraer tarifas por día
6. Devuelve JSON con todos los datos

###关键技术

- **Playwright**: Automatización del navegador
- **XDriver**: Parche anti-detección de bots
- **JavaScript Evaluation**: Extracción de datos del DOM
- **Asyncio**: Operaciones asíncronas para mejor performance

---

## Licencia

Este proyecto es solo para fines educativos. Usa bajo tu propio riesgo.

Respeto máximo a booking.com por su plataforma - este scraper no debe usarse para abusar de sus servicios.

---

## Recursos

- [XDriver GitHub](https://github.com/ultrafunkamsterdam/xdriver)
- [Playwright Docs](https://playwright.dev/python/)
- [Booking.com](https://www.booking.com)