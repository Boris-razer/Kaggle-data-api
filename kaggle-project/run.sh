#!/bin/bash

echo "=== ЗАПУСК СИСТЕМЫ KAGGLE API ==="

# Проверка зависимостей
echo "Проверка зависимостей..."
if ! command -v docker &> /dev/null; then
    echo "Ошибка: Docker не установлен"
    exit 1
fi

if ! command -v python &> /dev/null; then
    echo "Ошибка: Python не установлен"
    exit 1
fi

# Остановка старых контейнеров
echo "Остановка старых контейнеров..."
docker-compose down

# Запуск сервисов
echo "Запуск PostgreSQL и API..."
docker-compose up -d

echo "Ожидание запуска БД (30 секунд)..."
sleep 30

# Проверка запуска PostgreSQL
if docker-compose ps postgres | grep -q "Up"; then
    echo "PostgreSQL запущен"
else
    echo "Ошибка: PostgreSQL не запустился"
    exit 1
fi

# Загрузка данных
echo "Загрузка данных..."
if [ -d "data" ] && [ -n "$(ls -A data/*.csv 2>/dev/null)" ]; then
    python load_data.py
    echo "Данные загружены"
else
    echo "Предупреждение: В папке data нет CSV файлов"
fi

# Проверка API
echo "Проверка API..."
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/)
if [ "$response" = "200" ]; then
    echo "API работает"
else
    echo "Ошибка: API не отвечает"
    exit 1
fi

echo ""
echo "=== СИСТЕМА ЗАПУЩЕНА ==="
echo "API доступно: http://localhost:8000/"
echo "Документация: http://localhost:8000/docs"
echo "Данные: http://localhost:8000/data?table=my_data&limit=5"
echo ""
echo "Для нагрузочного теста: python simple_test.py"
echo "Для остановки: docker-compose down"