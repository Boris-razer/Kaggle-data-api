import pandas as pd
from sqlalchemy import create_engine
import os
from loguru import logger

# Настраиваем логи для загрузчика
logger.add(
    "load_data.log",
    rotation="10 MB",
    retention="10 days",
    level="INFO",
    format="{time:YYYY-MM-DD HH:mm:ss} | {level} | {message}",
    encoding="utf-8"
)


def main():
    # Подключаемся к БД
    DATABASE_URL = "postgresql://admin:password@localhost:5432/kaggle_db"
    engine = create_engine(DATABASE_URL)

    # Ищем CSV файл в папке data
    if not os.path.exists('data'):
        logger.error("Папка 'data' не найдена!")
        return

    csv_files = [f for f in os.listdir('data') if f.endswith('.csv')]

    if not csv_files:
        logger.error("В папке 'data' нет CSV файлов!")
        return

    # Берем CSV файл
    csv_file = f"data/{csv_files[0]}"
    logger.info(f"Найден файл: {csv_file}")

    try:
        # Читаем CSV файл
        logger.info("Читаем файл...")
        df = pd.read_csv(csv_file)

        logger.info(f"Прочитано: {len(df)} строк, {len(df.columns)} колонок")
        logger.info(f"Колонки: {list(df.columns)}")

        # Создаем имя для таблицы
        table_name = "my_data"

        # Загружаем в БД
        logger.info("Загружаю в базу данных...")
        df.to_sql(table_name, engine, if_exists='replace', index=False)

        logger.success(f"УСПЕХ! Данные загружены в таблицу '{table_name}'")
        logger.success(f"📊 Всего записей: {len(df)}")

        # Статистика
        logger.info("📈 Статистика данных:")
        for col in df.columns[:5]:  # Первые 5 колонок
            if df[col].dtype in ['int64', 'float64']:
                logger.info(f"   {col}: {df[col].mean():.2f} среднее")
            else:
                unique_count = df[col].nunique()
                logger.info(f"   {col}: {unique_count} уникальных значений")

    except Exception as e:
        logger.error(f" Ошибка при загрузке: {e}")


if __name__ == "__main__":
    logger.info(" Начинаю загрузку данных...")
    main()
    logger.info(" Загрузка данных завершена")