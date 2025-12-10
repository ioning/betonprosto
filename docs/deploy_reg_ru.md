### Развёртывание проекта на хостинге REG.RU (VPS + Docker)

Ниже описан базовый сценарий деплоя на виртуальный сервер (VPS) REG.RU с использованием Docker и `docker-compose`.

---

### 1. Подготовка сервера

1. **Создайте VPS** в панели REG.RU:
   - ОС: Ubuntu 22.04 LTS (или аналогичная современная версия).
   - Ресурсы: от 2 vCPU / 4 ГБ RAM (для dev/стартового prod) – по ситуации.
2. **Подключитесь по SSH**:
   ```bash
   ssh root@IP_СЕРВЕРА
   ```
3. **Обновите систему**:
   ```bash
   apt update && apt upgrade -y
   ```

---

### 2. Установка Docker и docker-compose

```bash
apt install -y ca-certificates curl gnupg
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg | sudo gpg --dearmor -o /etc/apt/keyrings/docker.gpg
echo \
  "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu \
  $(lsb_release -cs) stable" | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null
apt update
apt install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

Проверьте:

```bash
docker --version
docker compose version
```

---

### 3. Загрузка кода проекта на сервер

Варианты:

- **Git**:
  ```bash
  cd /opt
  git clone <ВАШ_GIT_РЕПОЗИТОРИЙ> beton-aggregator
  cd beton-aggregator
  ```

- **Архив** (если нет Git):
  - загрузить `.zip`/`.tar.gz` через панель/FTP,
  - распаковать в `/opt/beton-aggregator`.

Структура должна содержать `backend/`, `frontend/`, `docker-compose.yml` и папку `docs/`.

---

### 4. Настройка переменных окружения

Создайте файл `.env` в корне проекта (рядом с `docker-compose.yml`), например:

```bash
cd /opt/beton-aggregator
cat > .env << 'EOF'
POSTGRES_DB=beton
POSTGRES_USER=beton
POSTGRES_PASSWORD=СЛОЖНЫЙ_ПАРОЛЬ
DB_URL=postgres://beton:СЛОЖНЫЙ_ПАРОЛЬ@db:5432/beton
NEXT_PUBLIC_API_BASE_URL=https://ВАШ_ДОМЕН_ИЛИ_IP
EOF
```

Затем отредактируйте `docker-compose.yml`, чтобы использовать `.env` (при необходимости) или просто держите значения синхронизированными.

---

### 5. Первый запуск через Docker Compose

Из корня проекта:

```bash
docker compose up -d --build
```

Это поднимет:
- PostgreSQL (сервис `db`),
- backend (FastAPI, порт по умолчанию 8000),
- frontend (Next.js, порт по умолчанию 3000).

Проверьте работу:

- `curl http://127.0.0.1:8000/api/v1/health` на сервере,
- в браузере: `http://IP_СЕРВЕРА:3000`.

---

### 6. Настройка домена и nginx на REG.RU

1. В панели REG.RU:
   - привяжите домен к IP вашего VPS (A‑запись).
2. Установите nginx на сервере:
   ```bash
   apt install -y nginx
   ```
3. Создайте конфигурацию сайта, например `/etc/nginx/sites-available/beton.conf`:

```nginx
server {
    listen 80;
    server_name ВАШ_ДОМЕН;

    location / {
        proxy_pass http://127.0.0.1:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

4. Активируйте конфиг:

```bash
ln -s /etc/nginx/sites-available/beton.conf /etc/nginx/sites-enabled/beton.conf
nginx -t
systemctl restart nginx
```

Теперь домен должен открывать фронтенд, а запросы к `/api/...` будут проксироваться на backend.

---

### 7. HTTPS (Let’s Encrypt, кратко)

Рекомендуется выпустить бесплатный сертификат:

```bash
apt install -y certbot python3-certbot-nginx
certbot --nginx -d ВАШ_ДОМЕН
```

Следуйте инструкциям мастера. После этого nginx‑конфигурация будет автоматически дополнена блоком `listen 443 ssl`.

---

### 8. Обновление проекта

При изменении кода:

```bash
cd /opt/beton-aggregator
git pull          # или обновить код другим способом
docker compose up -d --build
```

Docker пересоберёт образы и перезапустит сервисы с новыми версиями.

---

### 9. Мини‑чек‑лист после деплоя

- [ ] Открывается главная страница по домену.
- [ ] Работает `/api/v1/health` через `https://ВАШ_ДОМЕН/api/v1/health`.
- [ ] Парсинг запускается через `POST /api/v1/admin/parsing/run` (пока без авторизации).
- [ ] В интерфейсе появляются поставщики и предложения после запуска парсинга.




