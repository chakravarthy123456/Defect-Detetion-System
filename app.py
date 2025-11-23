# app.py
from flask import Flask, request, jsonify, render_template
import csv, os

LOG = "ultra_log.csv"
app = Flask(__name__, template_folder="templates")

@app.route('/')
def index():
    last = None
    if os.path.exists(LOG):
        with open(LOG, "r") as f:
            lines = f.read().strip().splitlines()
            if len(lines) > 1:
                last = lines[-1].split(",")
    return render_template("index.html", last=last)

@app.route('/report', methods=['POST'])
def report():
    data = request.get_json()
    # just ack; serial_reader writes to CSV already
    return jsonify({"status":"ok"})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
