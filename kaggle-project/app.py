from fastapi import FastAPI
from sqlalchemy import create_engine, text
import uvicorn
from loguru import logger
import os

# Создаем папку для логов если ее нет
os.makedirs('/app/logs', exist_ok=True)

# Настраиваем логи для API
logger.add(
    "/app/logs/api.log",  # ← Путь ВНУТРИ контейнера
    rotation="10 MB",
    retention="10 days",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    encoding="utf-8"
)

# Также логируем в консоль для Docker
logger.add(
    lambda msg: print(msg, end=""),
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}"
)

# Подключаемся к БД
engine = create_engine("postgresql://admin:password@postgres:5432/kaggle_db")

app = FastAPI(title="Simple Data API")


@app.get("/")
def home():
    logger.info("Главная страница запрошена")
    return {
        "message": "Simple Data API работает!",
        "endpoints": [
            "GET /tables - список таблиц",
            "GET /data?table=имя_таблицы&limit=10 - данные из таблицы"
        ]
    }


@app.get("/tables")
def get_tables():
    logger.info("Запрос списка таблиц")
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """))
        tables = [row[0] for row in result]

    logger.info(f"Найдено таблиц: {len(tables)}")
    return {"tables": tables}


@app.get("/data")
def get_data(table: str = "my_data", limit: int = 10):
    logger.info(f"Запрос данных из таблицы {table}, лимит: {limit}")
    try:
        with engine.connect() as conn:
            result = conn.execute(
                text(f"SELECT * FROM {table} LIMIT {limit}")
            )
            data = result.fetchall()
            columns = result.keys()

            records = []
            for row in data:
                record = {}
                for i, col in enumerate(columns):
                    record[col] = row[i]
                records.append(record)

            logger.info(f"Возвращено записей: {len(records)}")
            return {
                "table": table,
                "data": records,
                "total_records": len(records)
            }

    except Exception as e:
        logger.error(f"Ошибка при запросе данных: {e}")
        return {"error": f"Ошибка: {str(e)}"}


@app.get("/health")
def health():
    logger.info("Проверка здоровья")
    return {"status": "ok", "database": "connected"}


if __name__ == "__main__":
    logger.info("🚀 Запускаю Simple Data API...")
    uvicorn.run(app, host="0.0.0.0", port=8000)