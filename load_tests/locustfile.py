import os
import sys
from locust import HttpUser, between, events, task

MAX_P95_MS = float(os.environ.get("LOAD_MAX_P95_MS", "500"))
MAX_ERROR_RATE = float(os.environ.get("LOAD_MAX_ERROR_RATE", "0.01"))


class NotesApiUser(HttpUser):
    """Simulated user hitting multiple Notes API endpoints."""

    wait_time = between(0.2, 0.8)

    def on_start(self):
        api_key = os.environ.get("LOAD_TEST_API_KEY", "").strip()
        self.headers = {"X-API-Key": api_key} if api_key else {}

    @task(2)
    def check_health(self):
        with self.client.get("/health", catch_response=True) as resp:
            if resp.status_code != 200:
                resp.failure(f"Unexpected status {resp.status_code}")

    @task(3)
    def list_notes(self):
        with self.client.get("/notes", headers=self.headers, catch_response=True) as resp:
            if resp.status_code != 200:
                resp.failure(f"Unexpected status {resp.status_code}")

    @task(3)
    def search_notes(self):
        with self.client.get(
            "/notes/search?q=note",
            headers=self.headers,
            name="/notes/search?q=[term]",
            catch_response=True,
        ) as resp:
            if resp.status_code != 200:
                resp.failure(f"Unexpected status {resp.status_code}")

    @task(1)
    def create_note(self):
        payload = {
            "title": "Load Test Note",
            "content": "Automated load testing entry.",
        }
        with self.client.post(
            "/notes",
            json=payload,
            headers=self.headers,
            catch_response=True,
        ) as resp:
            if resp.status_code != 201:
                resp.failure(f"Unexpected status {resp.status_code}")


@events.quitting.add_listener
def enforce_performance_goals(environment, **kwargs):
    """Fail the load test with exit code 1 if SLA thresholds are violated."""
    stats = environment.stats.total
    if stats.num_requests == 0:
        print("ERROR: No requests were recorded during the load test.", file=sys.stderr)
        environment.process_exit_code = 1
        return

    p95 = stats.get_response_time_percentile(0.95)
    error_rate = stats.fail_ratio
    avg_ms = stats.avg_response_time
    rps = stats.total_rps

    print("\n=== Load Test Summary ===")
    print(f"Total requests : {stats.num_requests}")
    print(f"Failures       : {stats.num_failures} ({error_rate * 100:.2f}%)")
    print(f"Avg response   : {avg_ms:.2f} ms")
    print(f"95th percentile: {p95:.2f} ms (limit: {MAX_P95_MS:.2f} ms)")
    print(f"Throughput     : {rps:.2f} req/s")

    if p95 > MAX_P95_MS:
        print(
            f"FAIL: 95th percentile {p95:.2f} ms exceeded limit {MAX_P95_MS:.2f} ms",
            file=sys.stderr,
        )
        environment.process_exit_code = 1
    if error_rate > MAX_ERROR_RATE:
        print(
            f"FAIL: error rate {error_rate * 100:.2f}% exceeded limit {MAX_ERROR_RATE * 100:.2f}%",
            file=sys.stderr,
        )
        environment.process_exit_code = 1
