# Evidencias de Pruebas E2E — Bookstore Inventory API

Este documento resume las pruebas ejecutadas sobre los endpoints de la API en entorno local, incluyendo casos exitosos y de error.

## Entorno de prueba
- Base URL principal: `http://127.0.0.1:8000`
- Usuario de prueba: `admin`
- Se utilizó autenticación JWT para endpoints protegidos.

## Matriz de resultados

| Endpoint | Método | Escenario | Status | Respuesta (resumen) |
|---|---|---|---:|---|
| `/health` | GET | Health check | 200 | `{"status":"ok"}` |
| `/auth/token/` | POST | Login válido | 200 | Retorna `access` y `refresh` |
| `/auth/token/refresh/` | POST | Refresh válido | 200 | Retorna nuevo `access` |
| `/books` | GET | Sin token | 401 | No autorizado |
| `/books` | GET | Token inválido | 401 | No autorizado |
| `/books` | POST | Crear libro válido | 201 | Retorna libro creado con `id` |
| `/books` | GET | Listado paginado | 200 | `count`, `next`, `previous`, `results` |
| `/books/{id}` | GET | Obtener por ID existente | 200 | Retorna libro |
| `/books/{id}` | PUT | Actualización válida | 200 | Retorna libro actualizado |
| `/books/search?category=Literatura` | GET | Filtro por categoría | 200 | Lista filtrada |
| `/books/low-stock?threshold=10` | GET | Umbral válido | 200 | Lista (vacía o con resultados) |
| `/books/{id}/calculate-price` | POST | Cálculo normal (API externa OK) | 200 | Incluye `exchange_rate`, `cost_local`, `selling_price_local`, `rate_source=external`, `calculation_timestamp` en formato `YYYY-MM-DDTHH:MM:SSZ` |
| `/books/{id}` | DELETE | Eliminación válida | 204 | Sin contenido |
| `/books` | POST | `cost_usd=0` | 400 | Validación rechazada |
| `/books` | POST | `stock_quantity=-1` | 400 | Validación rechazada |
| `/books` | POST | ISBN duplicado | 400 | Validación de unicidad |
| `/books/low-stock?threshold=abc` | GET | Threshold inválido | 400 | Error de parámetro |
| `/books/999999` | GET | ID inexistente | 404 | No encontrado |
| `/books/999999/calculate-price` | POST | ID inexistente | 404 | No encontrado |

## Evidencias específicas solicitadas

### 1) Fallback activo
Configuración temporal:
- `EXCHANGE_API_URL` inválida
- `DEFAULT_COP_RATE=4000.00`

Resultado:
- `POST /books/{id}/calculate-price` → `200`
- Respuesta clave:
```json
{
  "book_id": 3,
  "cost_usd": 10.0,
  "exchange_rate": 4000.0,
  "cost_local": 40000.0,
  "margin_percentage": 40.0,
  "selling_price_local": 56000.0,
  "currency": "COP",
  "rate_source": "fallback",
  "calculation_timestamp": "2026-04-01T03:04:30Z"
}
```

Formato esperado del timestamp: `YYYY-MM-DDTHH:MM:SSZ` (UTC, sin microsegundos).

### 2) Error 503 sin fallback válido
Configuración temporal:
- `EXCHANGE_API_URL` inválida
- `DEFAULT_COP_RATE=0`

Resultado:
- `POST /books/{id}/calculate-price` → `503`
- Respuesta:
```json
{"detail":"Exchange rate service unavailable and no fallback configured."}
```

## Conclusión
La API cumple con los flujos principales (auth + CRUD + filtros + cálculo de precio) y maneja correctamente validaciones y errores esperados (`400`, `401`, `404`, `503`) incluyendo el comportamiento de fallback para tasa de cambio.
