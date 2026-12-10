import json
from flask import Flask, request

app = Flask(__name__)

@app.post("/report")
def report():
    data = request.get_json()
    with open("testreport.json", "w") as f:
        json.dump(data, f, indent=2)
    print("Report received:", data["overall_status"], data["summary"])
    return "saved"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)