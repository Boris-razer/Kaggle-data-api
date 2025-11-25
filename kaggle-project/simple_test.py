import requests
import time
import threading
from loguru import logger
import subprocess
import os

logger.add("load_test.log", rotation="10 MB", retention="10 days", level="INFO")


def send_gmetric(metric_name, value, metric_type="uint32", units=""):
    """Отправляет метрику в gmetric"""
    try:
        cmd = [
            'gmetric',
            '-n', metric_name,
            '-v', str(value),
            '-t', metric_type,
            '-u', units
        ]
        subprocess.run(cmd, check=True, capture_output=True)
        logger.debug(f"📊 gmetric: {metric_name}={value}")
    except Exception as e:
        logger.warning(f"gmetric failed: {e}")


def make_request(request_id):
    try:
        start = time.time()
        response = requests.get("http://localhost:8000/data?table=my_data&limit=5", timeout=5)
        end = time.time()
        response_time = end - start

        if response.status_code == 200:
            # Отправляем метрики в gmetric
            send_gmetric("api_requests_total", 1)
            send_gmetric("api_response_time", int(response_time * 1000), units="ms")
            return True, response_time
        else:
            send_gmetric("api_errors_total", 1)
            return False, 0
    except Exception as e:
        send_gmetric("api_errors_total", 1)
        return False, 0


def run_load_test():
    logger.info("Тест 100 RPS на 10 секунд с gmetric")
    send_gmetric("load_test_started", 1)

    success_count = error_count = total_time = 0
    start_time = time.time()
    request_id = 0

    while time.time() < start_time + 10:
        batch_start = time.time()
        request_id += 1

        # Отправляем метрику RPS
        send_gmetric("target_rps", 100)

        threads = []
        results = []
        for i in range(100):
            thread = threading.Thread(target=lambda: results.append(make_request(request_id * 100 + i)))
            threads.append(thread)
            thread.start()

        for thread in threads:
            thread.join()

        batch_success = sum(1 for success, _ in results if success)
        batch_errors = 100 - batch_success

        success_count += batch_success
        error_count += batch_errors

        # Метрики производительности
        send_gmetric("requests_per_batch", batch_success)
        send_gmetric("errors_per_batch", batch_errors)

        elapsed = time.time() - batch_start
        if elapsed < 1:
            time.sleep(1 - elapsed)

    total_duration = time.time() - start_time
    actual_rps = success_count / total_duration

    # Финальные метрики
    send_gmetric("load_test_duration", int(total_duration), units="seconds")
    send_gmetric("total_requests", success_count + error_count)
    send_gmetric("successful_requests", success_count)
    send_gmetric("failed_requests", error_count)
    send_gmetric("actual_rps", int(actual_rps))
    send_gmetric("load_test_completed", 1)

    logger.success(f"📊 Результаты: {success_count}/1000 успешно, RPS: {actual_rps:.2f}")
    logger.success(f"⏱️  Ошибок: {error_count}")


if __name__ == "__main__":
    # Проверяем что gmetric установлен
    try:
        subprocess.run(['gmetric', '--version'], capture_output=True, check=True)
        logger.info("gmetric доступен")
    except:
        logger.warning("gmetric не установлен. Установите: sudo apt install ganglia-monitor")

    try:
        response = requests.get("http://localhost:8000/", timeout=5)
        if response.status_code == 200:
            logger.info("API работает")
            run_load_test()
        else:
            logger.error("API не отвечает")
    except Exception as e:
        logger.error(f"Ошибка: {e}")