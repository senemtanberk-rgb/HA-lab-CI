import os
from flask import Flask, jsonify

app = Flask(__name__)
INSTANCE = os.getenv("INSTANCE_NAME", "local")

@app.get("/")
def index():
    return jsonify(instance=INSTANCE, status="ok")

@app.get("/health")
def health():
    return jsonify(status="healthy", instance=INSTANCE)

if __name__ == "__main__":
    # Local teaching demo only; not a production WSGI setup.
    app.run(host="0.0.0.0", port=5000, use_reloader=False)
