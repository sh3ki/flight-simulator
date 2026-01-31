    from flask import Flask, Response
import requests

app = Flask(__name__)

ESP32_URL = "http://10.145.30.110/getKey"


@app.route("/getKey")
def get_key():
    try:
        r = requests.get(ESP32_URL, timeout=1)
        if r.status_code != 200:
            resp = Response(
                '{"key":"none","error":"esp32_status_%s"}' % r.status_code,
                mimetype="application/json",
            )
            resp.headers["Access-Control-Allow-Origin"] = "*"
            return resp
        text = (r.text or "").strip()
        if not text:
            resp = Response("{\"key\":\"none\",\"error\":\"empty\"}", mimetype="application/json")
            resp.headers["Access-Control-Allow-Origin"] = "*"
            return resp
        resp = Response(text, mimetype="application/json")
        resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp
    except Exception as exc:
        resp = Response(
            '{"key":"none","error":"%s"}' % str(exc).replace('"', "'"),
            mimetype="application/json",
        )
        resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp


@app.route("/status")
def status():
    try:
        r = requests.get(ESP32_URL, timeout=1)
        resp = Response(r.text, mimetype="application/json")
        resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp
    except Exception as exc:
        resp = Response(
            '{"error":"%s"}' % str(exc).replace('"', "'"),
            mimetype="application/json",
        )
        resp.headers["Access-Control-Allow-Origin"] = "*"
        return resp


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
