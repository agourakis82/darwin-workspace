"""
Performance and Load Tests for DARWIN Local Models Suite

Tests for performance characteristics, load handling, and scalability.
"""

import pytest
import time
import statistics
from concurrent.futures import ThreadPoolExecutor, as_completed
from fastapi.testclient import TestClient


@pytest.mark.performance
@pytest.mark.slow
@pytest.mark.requires_ollama
class TestResponseTime:
    """Performance tests for response time."""

    def test_cold_start_performance(self, test_client, skip_if_no_ollama):
        """Test cold start (first request) performance."""
        start_time = time.time()

        response = test_client.post(
            "/api/v1/ai/biomaterials",
            json={
                "query": "What are KEC metrics?",
                "max_tokens": 256
            }
        )

        cold_start_time = (time.time() - start_time) * 1000  # ms

        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True

        print(f"\n⏱️  Cold start time: {cold_start_time:.0f}ms")

        # Cold start should be under 15 seconds (model loading)
        assert cold_start_time < 15000

    def test_warm_request_performance(self, test_client, skip_if_no_ollama):
        """Test warm request (model already loaded) performance."""
        # Warm up
        test_client.post(
            "/api/v1/ai/biomaterials",
            json={"query": "Warmup"}
        )

        # Measure warm request
        times = []
        for _ in range(5):
            start_time = time.time()

            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={
                    "query": "Quick test query",
                    "max_tokens": 128
                }
            )

            request_time = (time.time() - start_time) * 1000
            times.append(request_time)

            assert response.status_code == 200

        avg_time = statistics.mean(times)
        median_time = statistics.median(times)
        min_time = min(times)
        max_time = max(times)

        print(f"\n⏱️  Warm request performance (5 requests):")
        print(f"   Average: {avg_time:.0f}ms")
        print(f"   Median:  {median_time:.0f}ms")
        print(f"   Min:     {min_time:.0f}ms")
        print(f"   Max:     {max_time:.0f}ms")

        # Warm requests should be under 5 seconds
        assert avg_time < 5000

    def test_token_generation_speed(self, test_client, skip_if_no_ollama):
        """Test token generation speed (tokens per second)."""
        response = test_client.post(
            "/api/v1/ai/biomaterials",
            json={
                "query": "Explain KEC metrics in detail",
                "max_tokens": 512
            }
        )

        assert response.status_code == 200
        data = response.json()

        tokens = data.get("tokens_generated", 0)
        time_ms = data.get("response_time_ms", 1)
        tokens_per_sec = (tokens / time_ms) * 1000

        print(f"\n🚀 Token generation speed:")
        print(f"   Tokens: {tokens}")
        print(f"   Time: {time_ms}ms")
        print(f"   Speed: {tokens_per_sec:.1f} tokens/sec")

        # Should generate at least 20 tokens/sec (conservative for local)
        assert tokens_per_sec > 20

    def test_different_query_lengths(self, test_client, skip_if_no_ollama):
        """Test performance with different query lengths."""
        queries = [
            ("Short query", "KEC?"),
            ("Medium query", "What are optimal KEC metrics for bone tissue engineering?"),
            ("Long query", "Provide a comprehensive analysis of how H_spectral entropy, k_forman curvature, sigma, and small-world properties interact in neural tissue engineering scaffolds with varying porosity gradients and mechanical properties")
        ]

        results = []
        for label, query in queries:
            start_time = time.time()

            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={"query": query, "max_tokens": 256}
            )

            elapsed = (time.time() - start_time) * 1000

            assert response.status_code == 200
            results.append((label, elapsed))

        print(f"\n📏 Performance by query length:")
        for label, elapsed in results:
            print(f"   {label}: {elapsed:.0f}ms")


@pytest.mark.performance
@pytest.mark.slow
@pytest.mark.requires_ollama
class TestConcurrency:
    """Performance tests for concurrent request handling."""

    def test_sequential_requests(self, test_client, skip_if_no_ollama):
        """Baseline: sequential request performance."""
        num_requests = 10

        start_time = time.time()

        for i in range(num_requests):
            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={"query": f"Test query {i}", "max_tokens": 128}
            )
            assert response.status_code == 200

        total_time = (time.time() - start_time) * 1000
        avg_time = total_time / num_requests

        print(f"\n📊 Sequential Performance ({num_requests} requests):")
        print(f"   Total time: {total_time:.0f}ms")
        print(f"   Avg per request: {avg_time:.0f}ms")

    def test_concurrent_requests_low(self, test_client, skip_if_no_ollama):
        """Test performance with low concurrency (2 concurrent)."""
        num_requests = 10
        max_workers = 2

        def make_request(i):
            start = time.time()
            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={"query": f"Test {i}", "max_tokens": 128}
            )
            elapsed = (time.time() - start) * 1000
            return response.status_code == 200, elapsed

        start_time = time.time()

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(make_request, i) for i in range(num_requests)]
            results = [f.result() for f in as_completed(futures)]

        total_time = (time.time() - start_time) * 1000
        success_rate = sum(1 for success, _ in results if success) / len(results) * 100
        times = [elapsed for _, elapsed in results]
        avg_time = statistics.mean(times)

        print(f"\n⚡ Concurrent Performance (2 workers, {num_requests} requests):")
        print(f"   Total time: {total_time:.0f}ms")
        print(f"   Avg per request: {avg_time:.0f}ms")
        print(f"   Success rate: {success_rate:.0f}%")

        assert success_rate == 100

    def test_concurrent_requests_medium(self, test_client, skip_if_no_ollama):
        """Test performance with medium concurrency (5 concurrent)."""
        num_requests = 20
        max_workers = 5

        def make_request(i):
            start = time.time()
            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={"query": f"Query {i}", "max_tokens": 128}
            )
            elapsed = (time.time() - start) * 1000
            return response.status_code == 200, elapsed

        start_time = time.time()

        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            futures = [executor.submit(make_request, i) for i in range(num_requests)]
            results = [f.result() for f in as_completed(futures)]

        total_time = (time.time() - start_time) * 1000
        success_rate = sum(1 for success, _ in results if success) / len(results) * 100
        times = [elapsed for _, elapsed in results]
        avg_time = statistics.mean(times)
        p95_time = sorted(times)[int(len(times) * 0.95)]

        print(f"\n⚡ Concurrent Performance (5 workers, {num_requests} requests):")
        print(f"   Total time: {total_time:.0f}ms")
        print(f"   Avg response: {avg_time:.0f}ms")
        print(f"   P95 response: {p95_time:.0f}ms")
        print(f"   Success rate: {success_rate:.0f}%")

        assert success_rate >= 90  # Allow some failures under load

    def test_burst_traffic(self, test_client, skip_if_no_ollama):
        """Test handling burst traffic."""
        burst_size = 10

        def make_request(i):
            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={"query": f"Burst {i}", "max_tokens": 64}
            )
            return response.status_code == 200

        # Send burst
        start_time = time.time()

        with ThreadPoolExecutor(max_workers=burst_size) as executor:
            futures = [executor.submit(make_request, i) for i in range(burst_size)]
            results = [f.result() for f in as_completed(futures)]

        burst_time = (time.time() - start_time) * 1000
        success_rate = sum(1 for success in results if success) / len(results) * 100

        print(f"\n💥 Burst Traffic ({burst_size} simultaneous):")
        print(f"   Burst completion: {burst_time:.0f}ms")
        print(f"   Success rate: {success_rate:.0f}%")

        # Should handle burst reasonably
        assert success_rate >= 80


@pytest.mark.performance
@pytest.mark.slow
@pytest.mark.requires_ollama
class TestScalability:
    """Tests for system scalability."""

    def test_different_models_concurrently(self, test_client, skip_if_no_ollama):
        """Test using different models concurrently."""
        endpoints = [
            "/api/v1/ai/biomaterials",
            "/api/v1/ai/medical",
            "/api/v1/ai/pharmacology",
            "/api/v1/ai/quantum"
        ]

        def make_request(endpoint):
            start = time.time()
            response = test_client.post(
                endpoint,
                json={"query": "Test", "max_tokens": 128}
            )
            elapsed = (time.time() - start) * 1000
            return response.status_code == 200, elapsed

        start_time = time.time()

        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(make_request, ep) for ep in endpoints]
            results = [f.result() for f in as_completed(futures)]

        total_time = (time.time() - start_time) * 1000
        success_rate = sum(1 for success, _ in results if success) / len(results) * 100

        print(f"\n🔄 Multi-Model Concurrency:")
        print(f"   Total time: {total_time:.0f}ms")
        print(f"   Success rate: {success_rate:.0f}%")

        assert success_rate >= 75  # Different models may have different load times

    def test_sustained_load(self, test_client, skip_if_no_ollama):
        """Test sustained load over time."""
        duration_seconds = 30
        requests_per_second = 2

        def make_request():
            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={"query": "Sustained load test", "max_tokens": 128}
            )
            return response.status_code == 200

        successes = 0
        failures = 0
        start_time = time.time()

        while (time.time() - start_time) < duration_seconds:
            cycle_start = time.time()

            for _ in range(requests_per_second):
                if make_request():
                    successes += 1
                else:
                    failures += 1

            # Wait for next cycle
            elapsed = time.time() - cycle_start
            if elapsed < 1.0:
                time.sleep(1.0 - elapsed)

        total_requests = successes + failures
        success_rate = (successes / total_requests * 100) if total_requests > 0 else 0

        print(f"\n⏰ Sustained Load ({duration_seconds}s, {requests_per_second} req/s):")
        print(f"   Total requests: {total_requests}")
        print(f"   Successes: {successes}")
        print(f"   Failures: {failures}")
        print(f"   Success rate: {success_rate:.1f}%")

        assert success_rate >= 95  # Should handle sustained load


@pytest.mark.performance
@pytest.mark.slow
class TestResourceUsage:
    """Tests for resource usage and efficiency."""

    def test_memory_stability(self, test_client, skip_if_no_ollama, skip_if_no_gpu):
        """Test memory usage stability over multiple requests."""
        import subprocess

        def get_gpu_memory():
            result = subprocess.run(
                ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                capture_output=True,
                text=True
            )
            return int(result.stdout.strip())

        # Baseline
        baseline_memory = get_gpu_memory()
        print(f"\n💾 Memory Usage:")
        print(f"   Baseline: {baseline_memory}MB")

        # Make multiple requests
        for i in range(10):
            test_client.post(
                "/api/v1/ai/biomaterials",
                json={"query": f"Memory test {i}", "max_tokens": 256}
            )

        # Check memory after requests
        final_memory = get_gpu_memory()
        print(f"   After 10 requests: {final_memory}MB")
        print(f"   Increase: {final_memory - baseline_memory}MB")

        # Memory should not grow excessively
        memory_growth = final_memory - baseline_memory
        assert memory_growth < 2000  # Less than 2GB growth

    def test_response_consistency(self, test_client, skip_if_no_ollama):
        """Test response time consistency."""
        times = []

        # Warm up
        test_client.post(
            "/api/v1/ai/biomaterials",
            json={"query": "Warmup"}
        )

        # Collect response times
        for i in range(20):
            start = time.time()
            response = test_client.post(
                "/api/v1/ai/biomaterials",
                json={"query": f"Consistency test {i}", "max_tokens": 128}
            )
            elapsed = (time.time() - start) * 1000
            times.append(elapsed)

            assert response.status_code == 200

        mean_time = statistics.mean(times)
        stdev_time = statistics.stdev(times)
        cv = (stdev_time / mean_time) * 100  # Coefficient of variation

        print(f"\n📊 Response Time Consistency (20 requests):")
        print(f"   Mean: {mean_time:.0f}ms")
        print(f"   Std Dev: {stdev_time:.0f}ms")
        print(f"   CV: {cv:.1f}%")

        # Coefficient of variation should be < 30% for consistency
        assert cv < 30
