#!/bin/bash

echo "=== ЗАГРУЗОЧНЫЙ ТЕСТ ==="

# Проверка что API работает
echo "Проверка API..."
response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/)
if [ "$response" != "200" ]; then
    echo "Ошибка: API не доступен"
    echo "Сначала запустите: ./run.sh"
    exit 1
fi

echo "Запуск теста 100 RPS..."
python simple_test.py

echo "Тест завершен"