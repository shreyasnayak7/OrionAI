import json
import time
from models.conversational_slm.router import route_request

# --------------------------------------------------
# TEST QUERIES
# --------------------------------------------------

TEST_QUERIES = [
    "Explain binary search algorithm",
    "Solve 3x^2 + 5x - 2 = 0",
    "Design multi-level cache hierarchy",
    "What is overfitting in machine learning?"
]


# --------------------------------------------------
# RUN BENCHMARK
# --------------------------------------------------

def run_benchmark():
    print("\n🚀 Starting Evaluation Benchmark...\n")

    results = []

    for i, query in enumerate(TEST_QUERIES, 1):
        print(f"Test {i}: {query}")

        response = route_request(
            task="explain",
            user_input=query,
            max_tokens=120
        )

        models = response.get("models_used")

        # Fix: handle single-model case
        if not models:
            single = response.get("model_used")
            models = [single] if single else []

        results.append({
            "query": query,
            "latency": response.get("latency", 0),
            "complexity": response.get("analysis", {}).get("complexity"),
            "models_used": models
        })

    return results


# --------------------------------------------------
# SUMMARY METRICS
# --------------------------------------------------

def summarize_results(results):

    total_latency = sum(r["latency"] for r in results)
    avg_latency = round(total_latency / len(results), 3)

    routing_stats = {}
    complexity_stats = {}

    for r in results:

        # Routing Distribution
        key = tuple(r["models_used"])
        routing_stats[key] = routing_stats.get(key, 0) + 1

        # Complexity Distribution
        comp = r["complexity"]
        complexity_stats[comp] = complexity_stats.get(comp, 0) + 1

    summary = {
        "average_latency_seconds": avg_latency,
        "routing_distribution": routing_stats,
        "complexity_distribution": complexity_stats
    }

    return summary


# --------------------------------------------------
# SAVE RESULTS
# --------------------------------------------------

def save_results(results, summary):

    # Fix: convert tuple keys to string for JSON
    summary["routing_distribution"] = {
        " + ".join(key): value
        for key, value in summary["routing_distribution"].items()
    }

    output = {
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "results": results,
        "summary": summary
    }

    with open("evaluation_results.json", "w") as f:
        json.dump(output, f, indent=4)

    print("\n📁 Results saved to evaluation_results.json")


# --------------------------------------------------
# MAIN
# --------------------------------------------------

if __name__ == "__main__":

    results = run_benchmark()

    summary = summarize_results(results)

    print("\n📊 Evaluation Summary")
    print("==================================================")
    print(f"Average Latency: {summary['average_latency_seconds']} seconds")
    print(f"Routing Distribution: {summary['routing_distribution']}")
    print(f"Complexity Distribution: {summary['complexity_distribution']}")
    print("==================================================")

    save_results(results, summary)
