import eventlet  # type: ignore

eventlet.monkey_patch()

from typing import TYPE_CHECKING
from eventlet import wsgi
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
    wsgi.server(eventlet.listen(("", 5000)), app)
