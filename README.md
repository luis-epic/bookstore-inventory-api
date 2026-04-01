# Bookstore Inventory API

REST API para gestión de inventario de librerías con Django, PostgreSQL, autenticación JWT y cálculo de precio sugerido en COP con tasa de cambio en tiempo real.

## Requisitos previos

- Python 3.12+
- Docker y Docker Compose (opción recomendada)
- PostgreSQL (si ejecutas sin Docker)
- `pip` para instalar dependencias

## Stack

- Django 5
- Django REST Framework
- Simple JWT
- PostgreSQL
- Requests (integración de tipo de cambio)

## Configuración de entorno

1. Copia variables de entorno:

```bash
cp .env.example .env
```

En Windows PowerShell:

```powershell
Copy-Item .env.example .env
```

2. Ajusta valores en `.env` si es necesario.

## Ejecución con Docker (recomendado)

```bash
docker compose up --build
```

La API queda disponible en `http://localhost:8000`.

## Ejecución local sin Docker

1. Crear y activar entorno virtual.

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

2. Instalar dependencias:

```bash
pip install -r requirements.txt
```

3. Configura variables de entorno para PostgreSQL local:

- Copia `.env.example` a `.env`
- Si usas PostgreSQL local, define `POSTGRES_HOST=localhost`
- Verifica que existan DB y usuario según `.env` (por defecto `bookstore` y `bookstore_user`)

4. Ejecuta migraciones:

```bash
python manage.py migrate
```

5. Crear usuario para autenticación:

```bash
python manage.py createsuperuser
```

6. Inicia servidor:

```bash
python manage.py runserver
```

## Endpoints principales

### Salud

- `GET /health`

### Autenticación JWT

- `POST /auth/token/`
- `POST /auth/token/refresh/`

Body para token:

```json
{
  "username": "admin",
  "password": "admin123"
}
```

### Books (requieren `Authorization: Bearer <token>`)

- `POST /books`
- `GET /books`
- `GET /books/{id}`
- `PUT /books/{id}`
- `DELETE /books/{id}`
- `GET /books/search?category=Literatura`
- `GET /books/low-stock?threshold=10`
- `POST /books/{id}/calculate-price`

## Ejemplos de uso de endpoints

Define variables en terminal:

```bash
BASE_URL=http://127.0.0.1:8000
TOKEN=<jwt_access_token>
BOOK_ID=1
```

### Obtener token JWT

```bash
curl -X POST "$BASE_URL/auth/token/" \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"admin123"}'
```

Windows PowerShell:

```powershell
$resp = Invoke-WebRequest -Uri "$BASE_URL/auth/token/" -Method POST -ContentType "application/json" -Body '{"username":"admin","password":"admin123"}'
$resp.Content | ConvertFrom-Json
```

### Crear libro

`POST /books`

```json
{
  "title": "El Quijote",
  "author": "Miguel de Cervantes",
  "isbn": "978-84-376-0494-7",
  "cost_usd": 15.99,
  "stock_quantity": 25,
  "category": "Literatura Clásica",
  "supplier_country": "ES"
}
```

```bash
curl -X POST "$BASE_URL/books" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"El Quijote","author":"Miguel de Cervantes","isbn":"978-84-376-0494-7","cost_usd":15.99,"stock_quantity":25,"category":"Literatura Clásica","supplier_country":"ES"}'
```

Windows PowerShell:

```powershell
$body = @{title="El Quijote";author="Miguel de Cervantes";isbn="978-84-376-0494-7";cost_usd=15.99;stock_quantity=25;category="Literatura Clásica";supplier_country="ES"} | ConvertTo-Json
$resp = Invoke-WebRequest -Uri "$BASE_URL/books" -Method POST -Headers @{"Authorization"="Bearer $TOKEN";"Content-Type"="application/json"} -Body $body
$resp.Content | ConvertFrom-Json
```

### Listar libros

```bash
curl -X GET "$BASE_URL/books" -H "Authorization: Bearer $TOKEN"
```

Windows PowerShell:

```powershell
$resp = Invoke-WebRequest -Uri "$BASE_URL/books" -Headers @{"Authorization"="Bearer $TOKEN"}
$resp.Content | ConvertFrom-Json
```

### Obtener libro por ID

```bash
curl -X GET "$BASE_URL/books/$BOOK_ID" -H "Authorization: Bearer $TOKEN"
```

Windows PowerShell:

```powershell
$resp = Invoke-WebRequest -Uri "$BASE_URL/books/$BOOK_ID" -Headers @{"Authorization"="Bearer $TOKEN"}
$resp.Content | ConvertFrom-Json
```

### Actualizar libro

```bash
curl -X PUT "$BASE_URL/books/$BOOK_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"title":"El Quijote Edición Revisada","author":"Miguel de Cervantes","isbn":"978-84-376-0494-7","cost_usd":18.50,"stock_quantity":20,"category":"Literatura Clásica","supplier_country":"ES"}'
```

Windows PowerShell:

```powershell
$body = @{title="El Quijote Edición Revisada";author="Miguel de Cervantes";isbn="978-84-376-0494-7";cost_usd=18.50;stock_quantity=20;category="Literatura Clásica";supplier_country="ES"} | ConvertTo-Json
$resp = Invoke-WebRequest -Uri "$BASE_URL/books/$BOOK_ID" -Method PUT -Headers @{"Authorization"="Bearer $TOKEN";"Content-Type"="application/json"} -Body $body
$resp.Content | ConvertFrom-Json
```

### Buscar por categoría

```bash
curl -X GET "$BASE_URL/books/search?category=Literatura" -H "Authorization: Bearer $TOKEN"
```

Windows PowerShell:

```powershell
$resp = Invoke-WebRequest -Uri "$BASE_URL/books/search?category=Literatura" -Headers @{"Authorization"="Bearer $TOKEN"}
$resp.Content | ConvertFrom-Json
```

### Obtener low stock

```bash
curl -X GET "$BASE_URL/books/low-stock?threshold=10" -H "Authorization: Bearer $TOKEN"
```

Windows PowerShell:

```powershell
$resp = Invoke-WebRequest -Uri "$BASE_URL/books/low-stock?threshold=10" -Headers @{"Authorization"="Bearer $TOKEN"}
$resp.Content | ConvertFrom-Json
```

### Calcular precio en COP

```bash
curl -X POST "$BASE_URL/books/$BOOK_ID/calculate-price" -H "Authorization: Bearer $TOKEN"
```

Windows PowerShell:

```powershell
$resp = Invoke-WebRequest -Uri "$BASE_URL/books/$BOOK_ID/calculate-price" -Method POST -Headers @{"Authorization"="Bearer $TOKEN"}
$resp.Content | ConvertFrom-Json
```

## Ejemplo respuesta cálculo de precio

`POST /books/1/calculate-price`

```json
{
  "book_id": 1,
  "cost_usd": "15.99",
  "exchange_rate": "4100.25",
  "cost_local": "65562.99",
  "margin_percentage": "40.00",
  "selling_price_local": "91788.19",
  "currency": "COP",
  "rate_source": "external",
  "calculation_timestamp": "2026-03-31T21:30:00Z"
}
```

Formato esperado para `calculation_timestamp`: `YYYY-MM-DDTHH:MM:SSZ` (UTC, sin microsegundos).

### Eliminar libro

```bash
curl -X DELETE "$BASE_URL/books/$BOOK_ID" -H "Authorization: Bearer $TOKEN"
```

Windows PowerShell:

```powershell
Invoke-WebRequest -Uri "$BASE_URL/books/$BOOK_ID" -Method DELETE -Headers @{"Authorization"="Bearer $TOKEN"}
```

## Reglas de negocio implementadas

- `cost_usd > 0`
- `stock_quantity >= 0`
- ISBN con formato válido (10 o 13)
- ISBN único
- `selling_price_local` solo se actualiza desde `calculate-price`
- Fallback de tasa de cambio usando `DEFAULT_COP_RATE`

## Códigos de error esperados

- `400`: validaciones
- `401`/`403`: acceso no autorizado
- `404`: recurso no encontrado
- `500`: error interno
- `503`: servicio de tipo de cambio no disponible sin fallback válido

## Postman

La colección está en:

- `postman/Bookstore-Inventory-API.postman_collection.json`

Importa la colección y define variables de entorno:

- `base_url` = `http://localhost:8000`
- `token` = JWT access token
- `book_id` = id del libro para pruebas
