# Guía de Despliegue Seguro con HTTPS

Esta guía documenta el proceso de despliegue en producción con certificados SSL/TLS y todas las medidas de seguridad recomendadas.

## Requisitos

- Servidor VPS con Ubuntu 22.04+ o similar
- Docker y Docker Compose instalados
- Dominio configurado apuntando al servidor
- Acceso SSH con privilegios sudo

## Paso 1: Preparar el Servidor

```bash
# Actualizar sistema
sudo apt update && sudo apt upgrade -y

# Instalar Docker
sudo apt install -y docker.io docker-compose-plugin

# Habilitar Docker
sudo systemctl enable docker
sudo systemctl start docker

# Añadir usuario al grupo docker
sudo usermod -aG docker $USER
```

## Paso 2: Configurar Let's Encrypt (SSL Gratuito)

```bash
# Instalar Certbot
sudo apt install -y certbot

# Generar certificado (reemplaza tu-dominio.com)
sudo certbot certonly --standalone -d tu-dominio.com -d www.tu-dominio.com

# Generar DH parameters para SSL más seguro
sudo openssl dhparam -out /etc/ssl/certs/dhparam.pem 2048

# Configurar renovación automática
echo "0 12 * * * /usr/bin/certbot renew --quiet" | sudo crontab -
```

## Paso 3: Configurar Variables de Entorno

Copia el archivo `.env.example` a `.env` y configura:

```env
# Database
DJANGO_SECRET_KEY=tu-clave-secrega-muy-larga-y-aleatoria-aqui
DEBUG=False
ALLOWED_HOSTS=tu-dominio.com,www.tu-dominio.com
POSTGRES_DB=bookstore
POSTGRES_USER=bookstore_user
POSTGRES_PASSWORD=contraseña-muy-segura-123
POSTGRES_HOST=db
POSTGRES_PORT=5432

# Security HTTPS Settings
SECURE_SSL_REDIRECT=True
SESSION_COOKIE_SECURE=True
CSRF_COOKIE_SECURE=True
SECURE_HSTS_SECONDS=31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS=True
SECURE_HSTS_PRELOAD=True

# Exchange API
DEFAULT_COP_RATE=4000.00
EXCHANGE_API_TIMEOUT=8
```

**IMPORTANTE:**
- Genera una `DJANGO_SECRET_KEY` segura: `openssl rand -base64 50`
- Usa una contraseña fuerte para PostgreSQL
- Nunca commitees el archivo `.env`

## Paso 4: Actualizar Configuración Nginx

Edita `nginx/bookstore-api-ssl.conf` y reemplaza:
- `your-domain.com` con tu dominio real
- `www.your-domain.com` con tu dominio real

## Paso 5: Desplegar

```bash
# Clonar repositorio
git clone https://github.com/luis-epic/bookstore-inventory-api.git
cd bookstore-inventory-api

# Copiar configuración de entorno
cp .env.example .env
# EDITAR .env con tus valores seguros

# Construir e iniciar servicios
docker compose -f docker-compose.prod.yml up -d --build

# Crear superusuario
sudo docker compose -f docker-compose.prod.yml exec web python manage.py createsuperuser

# Verificar estado
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml logs -f
```

## Paso 6: Verificar Seguridad

### Probar SSL

```bash
# Verificar certificado
curl -vI https://tu-dominio.com

# Verificar headers de seguridad
curl -I https://tu-dominio.com
```

Debes ver:
```
HTTP/2 200
strict-transport-security: max-age=31536000; includeSubDomains; preload
x-frame-options: SAMEORIGIN
x-content-type-options: nosniff
x-xss-protection: 1; mode=block
referrer-policy: strict-origin-when-cross-origin
```

### Probar endpoints

```bash
# Health check (sin auth)
curl https://tu-dominio.com/health/

# Obtener token
curl -X POST https://tu-dominio.com/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"tu-password"}'
```

## Paso 7: Mantenimiento

### Actualizar aplicación

```bash
cd bookstore-inventory-api
git pull origin main
docker compose -f docker-compose.prod.yml down
docker compose -f docker-compose.prod.yml up -d --build
```

### Backup de base de datos

```bash
# Crear backup
docker compose -f docker-compose.prod.yml exec db pg_dump -U bookstore_user bookstore > backup_$(date +%Y%m%d).sql

# Restaurar backup
cat backup_20240115.sql | docker compose -f docker-compose.prod.yml exec -T db psql -U bookstore_user -d bookstore
```

### Monitoreo

```bash
# Ver logs
docker compose -f docker-compose.prod.yml logs -f

# Ver uso de recursos
docker stats

# Verificar certificado SSL (fecha de expiración)
echo | openssl s_client -servername tu-dominio.com -connect tu-dominio.com:443 2>/dev/null | openssl x509 -noout -dates
```

## Medidas de Seguridad Implementadas

### Capa de Aplicación (Django)

- ✅ `DEBUG=False` en producción
- ✅ `SECRET_KEY` aleatoria y segura
- ✅ `ALLOWED_HOSTS` restringido
- ✅ HTTPS forzoso (`SECURE_SSL_REDIRECT`)
- ✅ Cookies seguras (`SESSION_COOKIE_SECURE`, `CSRF_COOKIE_SECURE`)
- ✅ HSTS habilitado con preload
- ✅ Protección XSS y clickjacking
- ✅ JWT con expiración corta (30 min access, 1 día refresh)

### Capa de Transporte (Nginx)

- ✅ TLS 1.2 y 1.3 únicamente
- ✅ Ciphers fuertes (ECDHE con AES-GCM)
- ✅ DH parameters de 2048 bits
- ✅ Redirección HTTP → HTTPS automática
- ✅ Headers de seguridad (CSP, HSTS, X-Frame, etc.)
- ✅ Gzip compression habilitado

### Capa de Infraestructura (Docker)

- ✅ Red interna aislada
- ✅ Volumes persistentes para datos
- ✅ Healthchecks configurados
- ✅ Reinicio automático (`unless-stopped`)
- ✅ Sin exposición directa de puertos de DB

## Troubleshooting

### Certificado SSL expirado

```bash
# Renovar manualmente
sudo certbot renew

# Recargar Nginx
docker compose -f docker-compose.prod.yml exec nginx nginx -s reload
```

### Error 502 Bad Gateway

```bash
# Verificar que web está corriendo
docker compose -f docker-compose.prod.yml ps

# Ver logs de la app
docker compose -f docker-compose.prod.yml logs web
```

### Problemas de permisos con certificados

```bash
# Asegurar permisos correctos
sudo chmod 755 /etc/letsencrypt/live/
sudo chmod 755 /etc/letsencrypt/archive/
```

## Escaneo de Seguridad Recomendado

Usa estas herramientas para verificar la seguridad de tu despliegue:

1. **SSL Labs**: https://www.ssllabs.com/ssltest/
2. **Security Headers**: https://securityheaders.com/
3. **Mozilla Observatory**: https://observatory.mozilla.org/

---

**Nota**: Esta configuración está lista para producción con las mejores prácticas de seguridad. Asegúrate de mantener actualizados Docker, Nginx y las dependencias del proyecto.
