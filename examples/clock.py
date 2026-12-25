import datetime
import json
import threading
import time
from typing import TYPE_CHECKING
from flask import Flask, render_template
from flask_sock import Sock

if TYPE_CHECKING:
    from simple_websocket import Server

app = Flask(__name__)
app.config["SOCK_SERVER_OPTIONS"] = {"ping_interval": 25}

sock = Sock(app)

client_list: list["Server"] = []


@app.route("/")
def index() -> str:
    return render_template("clock.html")


def send_time() -> None:
    while True:
        time.sleep(1)
        clients = client_list.copy()
        for client in clients:
            try:
                client.send(
                    json.dumps(
                        {"text": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
                    )
                )
            except:
                client_list.remove(client)


@sock.route("/clock")
def clock(ws: "Server") -> None:
    client_list.append(ws)
    while True:
        data = ws.receive()
        if data == "stop":
            break
    client_list.remove(ws)


if __name__ == "__main__":
    t = threading.Thread(target=send_time)
    t.daemon = True
    t.start()
    app.run()
