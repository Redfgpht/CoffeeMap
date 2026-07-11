# Coffee Map API

API для карты кофеен с отзывами и рейтингами.

## Технологии
- FastAPI
- SQLAlchemy + SQLite
- JWT-аутентификация
- Pydantic

## Установка и запуск
1. Клонируйте репозиторий:
   ```bash
   git clone https://github.com/ваш_логин/coffee-map-api.git
   cd coffee-map-api
   ```
2. Создайте виртуальное окружение:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # Linux/Mac
   .venv\Scripts\activate     # Windows
   ```
3. Установите зависимости:
   ```bash
   pip install -r requirements.txt
   ```
4. Создайте файл `.env` (скопируйте из `.env.example`) и заполните SECRET_KEY.
5. Запустите сервер:
   ```bash
   uvicorn app.main:app --reload
   ```
6. Откройте `http://localhost:8000/docs` для тестирования.

## Планы по развитию
- [ ] Геокодирование адресов
- [ ] Загрузка фотографий
- [ ] Переход на PostgreSQL + PostGIS
- [ ] Кеширование через Redis
