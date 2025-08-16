import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

ACCESS_TOKEN = os.environ.get("WHATSAPP_ACCESS_TOKEN")
PHONE_NUMBER_ID = os.environ.get("WHATSAPP_PHONE_NUMBER_ID")

def check_numbers(numbers):
    url = f"https://graph.facebook.com/v18.0/{PHONE_NUMBER_ID}/contacts"
    headers = {
        "Authorization": f"Bearer {ACCESS_TOKEN}",
        "Content-Type": "application/json"
    }
    payload = {
        "blocking": "wait",
        "contacts": numbers,
        "force_check": True
    }
    response = requests.post(url, headers=headers, json=payload).json()

    registered = []
    unregistered = []

    if "contacts" in response:
        for c in response["contacts"]:
            registered.append(c["input"])

    if "errors" in response:
        for e in response["errors"]:
            unregistered.append(e["input"])

    return {"registered": registered, "unregistered": unregistered}

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        data = request.get_json()
        numbers = [num.strip() for num in data.get("numbers", [])]
        results = check_numbers(numbers)
        return jsonify(results)
    return """
    <h2>WhatsApp Number Checker</h2>
    <form method="post" onsubmit="sendNumbers(event)">
      <textarea id="nums" rows="6" cols="30" placeholder="Enter numbers separated by comma"></textarea><br><br>
      <button type="submit">Check</button>
    </form>
    <h3>Results:</h3>
    <pre id="result"></pre>
    <script>
      async function sendNumbers(e){
        e.preventDefault();
        let nums = document.getElementById("nums").value.split(",");
        let res = await fetch("/", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({numbers: nums})
        });
        let data = await res.json();
        document.getElementById("result").innerText =
          "✅ Registered:\n" + data.registered.join("\n") +
          "\n\n❌ Unregistered:\n" + data.unregistered.join("\n");
      }
    </script>
    """

if __name__ == "__main__":
    app.run(debug=True)
