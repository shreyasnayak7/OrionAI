import time

def measure_latency(func):
    def wrapper(*args, **kwargs):
        start = time.time()
        result = func(*args, **kwargs)
        end = time.time()
        latency = round(end - start, 3)
        return result, latency
    return wrapper


def estimate_tokens(text: str) -> int:
    # rough estimate (good enough for Day 5)
    return len(text.split())
