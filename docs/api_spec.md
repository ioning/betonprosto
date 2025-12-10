### Черновик спецификации REST API

> Детальная формализация (OpenAPI/Swagger) может быть вынесена в отдельный YAML/JSON, здесь – текстовое описание основных ресурсов.

---

### 1. Общие положения

- Базовый URL: `/api/v1/`
- Формат данных: JSON.
- Аутентификация:
  - публичные эндпоинты (каталог, аналитика) – без авторизации,
  - админские эндпоинты – через токен/сессию (будет уточнено).

---

### 2. Поставщики

**GET `/api/v1/suppliers`**

- Описание: получить список поставщиков.
- Параметры запроса (query):
  - `search` (string, optional) – поиск по названию.
  - `region` (string, optional) – фильтр по региону.
  - `ordering` (string, optional) – `rating_desc`, `name_asc`, `name_desc`.
  - `page` (int, optional) – номер страницы.
  - `page_size` (int, optional) – размер страницы.
- Ответ (пример):
  - `count` – общее количество.
  - `results` – массив поставщиков:
    - `id`, `name`, `region`, `rating_score`, `website`, `phone`.

**GET `/api/v1/suppliers/{id}`**

- Описание: получить детальную информацию о поставщике.
- Ответ:
  - базовые данные (название, контакты, сайт, адрес),
  - рейтинг и его разложение по факторам,
  - краткая сводка по предложениям (количество, диапазон цен).

---

### 3. Предложения (offers)

**GET `/api/v1/offers`**

- Описание: получить список предложений по бетону.
- Параметры запроса:
  - `brand` (string, optional) – марка бетона (например, `M300`).
  - `price_min`, `price_max` (number, optional) – диапазон цены.
  - `region` (string, optional) – район/локация.
  - `has_pump` (bool, optional).
  - `winter_supply` (bool, optional).
  - `supplier_id` (int, optional).
  - `ordering` (string, optional) – `price_asc`, `price_desc`, `updated_desc`, `rating_desc`.
  - `page`, `page_size`.
- Ответ:
  - `count`, `results` – массив объектов:
    - `id`, `supplier_id`, `supplier_name`,
    - `concrete_brand`, `price_per_m3`, `currency`,
    - `delivery_price`, `min_order_volume`, `delivery_area`,
    - `has_pump`, `winter_supply`,
    - `rating_score` (поставщика),
    - `last_seen_at`.

**GET `/api/v1/offers/{id}`**

- Описание: получить детали конкретного предложения.

---

### 4. Аналитика

**GET `/api/v1/analytics/market`**

- Описание: получить агрегированную аналитику рынка.
- Параметры:
  - `brand` (string, optional) – марка бетона.
  - `region` (string, optional).
  - `period` (string, optional, в будущем – `7d`, `30d`, `90d` и т.п.).
- Ответ (примерно):
  - `avg_price` – средняя цена по выбранной марке/региону.
  - `min_price`, `max_price`.
  - `suppliers_count`, `offers_count`.
  - массив `by_brand` – список марок с их средними ценами.

---

### 5. Админ‑эндпоинты

**POST `/api/v1/admin/parsing/run`**

- Описание: ручной запуск задач парсинга.
- Требует аутентификации администратора.
- Тело запроса (опционально):
  - `sources` – список конкретных источников для запуска.
- Ответ:
  - статус принятия задачи.

**GET `/api/v1/admin/parsing/logs`**

- Описание: получить список логов парсинга.
- Параметры:
  - `source_name` (optional),
  - `status` (optional),
  - `page`, `page_size`.
- Ответ:
  - `count`, `results` – массив логов:
    - `id`, `source_name`, `started_at`, `finished_at`, `status`, `items_fetched`, `error_message`.

**GET `/api/v1/admin/suppliers` / `POST /api/v1/admin/suppliers` / `PATCH /api/v1/admin/suppliers/{id}`**

- CRUD‑операции над поставщиками (только для админов).

---

### 6. Структура ошибок

- Все ошибки возвращают JSON в формате:
  - `error_code` – машинно‑читаемый код,
  - `message` – человеко‑читаемое описание,
  - `details` (optional) – дополнительные сведения.




