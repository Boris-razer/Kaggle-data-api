import requests
import time
import threading
from loguru import logger

# Настройка логирования
logger.add("load_test.log", rotation="1 MB", level="INFO")


class LoadTester:
    def __init__(self, base_url, requests_per_second=100, duration=10):
        self.base_url = base_url
        self.requests_per_second = requests_per_second
        self.duration = duration
        self.success_count = 0
        self.error_count = 0
        self.total_response_time = 0

    def make_request(self, request_id):
        try:
            start_time = time.time()
            response = requests.get(f"{self.base_url}/data?limit=5", timeout=10)
            end_time = time.time()
            response_time = end_time - start_time

            if response.status_code == 200:
                self.success_count += 1
                self.total_response_time += response_time
                if request_id % 20 == 0:  # Логируем каждые 20 запросов
                    logger.info(f"Request {request_id}: {response_time:.3f}s - {len(response.json()['data'])} records")
            else:
                self.error_count += 1
                logger.error(f"Request {request_id} failed with status: {response.status_code}")
        except Exception as e:
            self.error_count += 1
            logger.error(f"Request {request_id} failed: {e}")

    def run_test(self):
        logger.info(f"🚀 Starting load test: {self.requests_per_second} RPS for {self.duration} seconds")

        start_time = time.time()
        end_time = start_time + self.duration
        request_id = 0

        while time.time() < end_time:
            batch_start = time.time()
            request_id += 1

            threads = []
            for i in range(self.requests_per_second):
                thread = threading.Thread(target=self.make_request, args=(request_id * 100 + i,))
                threads.append(thread)
                thread.start()

            for thread in threads:
                thread.join()

            # Задержка для поддержания RPS
            elapsed = time.time() - batch_start
            if elapsed < 1:
                time.sleep(1 - elapsed)

        total_time = time.time() - start_time
        total_requests = self.success_count + self.error_count
        actual_rps = total_requests / total_time
        avg_response_time = self.total_response_time / self.success_count if self.success_count > 0 else 0

        logger.info("📊 Load test completed:")
        logger.info(f"   Total requests: {total_requests}")
        logger.info(f"   Successful: {self.success_count}")
        logger.info(f"   Errors: {self.error_count}")
        logger.info(f"   Actual RPS: {actual_rps:.2f}")
        logger.info(f"   Avg response time: {avg_response_time:.3f}s")
        logger.info(f"   Success rate: {(self.success_count / total_requests) * 100:.2f}%")
        logger.info(f"   Test duration: {total_time:.2f}s")


if __name__ == "__main__":
    # Оптимальные настройки: 100 RPS на 10 секунд
    tester = LoadTester("http://localhost:8000", requests_per_second=100, duration=10)
    tester.run_test()