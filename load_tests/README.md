# Load Tests (Locust)

These scripts test the Notes API under concurrent traffic using [Locust](https://locust.io/).

## Performance Goals (SLAs)
- **95th percentile response time (p95):** under `500 ms`
- **Error rate:** under `1%`

## Running Manually (Headless)

Make sure `locust` is installed (`pip install locust`), start the app, and set `LOAD_TEST_API_KEY` if `API_KEY` is configured on the server:

### 1. Baseline Test (10 users for 30s)
```bash
locust -f load_tests/locustfile.py --headless -u 10 -r 2 -t 30s --host http://localhost:5000 --csv=load_results/baseline --html=load_results/report.html
```

### 2. Stress Test (step up users to find breaking point)
```bash
locust -f load_tests/locustfile.py --headless -u 100 -r 10 -t 60s --host http://localhost:5000 --csv=load_results/stress
```

### 3. Spike Test (sudden jump in users)
```bash
locust -f load_tests/locustfile.py --headless -u 150 -r 150 -t 30s --host http://localhost:5000 --csv=load_results/spike
```

### 4. Soak Test (moderate load over several minutes)
```bash
locust -f load_tests/locustfile.py --headless -u 25 -r 5 -t 5m --host http://localhost:5000 --csv=load_results/soak
```
