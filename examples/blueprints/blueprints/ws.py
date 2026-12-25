from typing import TYPE_CHECKING
from flask_sock import Sock

if TYPE_CHECKING:
    from simple_websocket import Server

sock = Sock()


@sock.route("/echo")
def echo(ws: "Server") -> None:
    while True:
        data = ws.receive()
        if data is None or data == "close":
            break
        ws.send(data)
