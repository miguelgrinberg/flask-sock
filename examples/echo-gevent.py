from gevent import monkey

monkey.patch_all()

from typing import TYPE_CHECKING
from gevent.pywsgi import WSGIServer
from flask import Flask, render_template
from flask_sock import Sock

if TYPE_CHECKING:
    from simple_websocket import Server

app = Flask(__name__)
app.config["SOCK_SERVER_OPTIONS"] = {"ping_interval": 25}

sock = Sock(app)


@app.route("/")
def index() -> str:
    return render_template("index.html")


@sock.route("/echo")
def echo(ws: "Server") -> None:
    while True:
        data = ws.receive()
        if data is None or data == "close":
            break
        ws.send(data)


if __name__ == "__main__":
    WSGIServer(("127.0.0.1", 5000), app).serve_forever()
