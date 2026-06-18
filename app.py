from flask import Flask, jsonify, send_from_directory, request
from flask_cors import CORS
from algorithms import run_analysis
import os

app = Flask(__name__, static_folder="static")
CORS(app)

@app.route("/")
def index():
    return send_from_directory(".", "index.html")

@app.route("/analyze", methods=["GET"])
def analyze():
    try:
        n = int(request.args.get("n", 10))
        n = max(4, min(n, 300))   # clamp 4–300
        src = 0
        result = run_analysis(n, src)

        # Build scale data (5 points)
        scale_sizes = [max(4, n // 4), n // 2, n, n + n // 2, n * 2]
        scale_sizes = [min(s, 300) for s in scale_sizes]
        scale = []
        for s in scale_sizes:
            r = run_analysis(s, 0)
            scale.append({
                "n": s,
                "dijkstra":      r["dijkstra"]["time"],
                "bellman_ford":  r["bellman_ford"]["time"],
                "floyd_warshall": r["floyd_warshall"]["time"],
            })

        # Distances table (first 10 nodes)
        limit = min(10, n)
        distances = []
        for i in range(limit):
            def fmt(v):
                return "∞" if v == float('inf') else v
            distances.append({
                "node": i,
                "dijkstra":      fmt(result["dijkstra"]["dist"][i]),
                "bellman_ford":  fmt(result["bellman_ford"]["dist"][i]),
                "floyd_warshall": fmt(result["floyd_warshall"]["dist"][i]),
            })

        return jsonify({
            "n": n,
            "src": src,
            "time": {
                "dijkstra":      result["dijkstra"]["time"],
                "bellman_ford":  result["bellman_ford"]["time"],
                "floyd_warshall": result["floyd_warshall"]["time"],
            },
            "memory": {
                "dijkstra":      result["dijkstra"]["memory"],
                "bellman_ford":  result["bellman_ford"]["memory"],
                "floyd_warshall": result["floyd_warshall"]["memory"],
            },
            "scale": scale,
            "distances": distances,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    print("\n  ┌─────────────────────────────────────────────┐")
    print("  │  Shortest Path Analyzer  →  localhost:5000  │")
    print("  └─────────────────────────────────────────────┘\n")
    app.run(debug=True, port=5000)
