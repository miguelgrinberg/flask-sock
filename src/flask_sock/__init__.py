from collections.abc import Callable
from functools import wraps
from typing import Any
from flask import Flask, Blueprint, request, Response, current_app, abort
from simple_websocket import Server, ConnectionClosed, OriginNotAllowed


class Sock:
    """Instantiate the Flask-Sock extension.

    :param app: The Flask application instance. If not provided, it must be
                initialized later by calling the :func:`Sock.init_app` method.
    """

    def __init__(self, app: Flask | None = None):
        self.app = None
        self.bp: Blueprint | None = None
        if app is not None:
            self.app = app
            self.init_app(app)

    def init_app(self, app: Flask) -> None:
        """Initialize the Flask-Socket extension.


        :param app: The Flask application instance. This method only needs to
                    be called if the application instance was not passed as
                    an argument to the constructor.
        """
        if self.bp:
            app.register_blueprint(self.bp)
        self.app = app

    def route(
        self, path: str, bp: Blueprint | None = None, **kwargs: Any
    ) -> Callable[[Callable[..., None]], None]:
        """Decorator to create a WebSocket route.

        The decorated function will be invoked when a WebSocket client
        establishes a connection, with a WebSocket connection object passed
        as an argument. Example::

            @sock.route('/ws')
            def websocket_route(ws):
                # The ws object has the following methods:
                # - ws.send(data)
                # - ws.receive(timeout=None)
                # - ws.close(reason=None, message=None)

        If the route has variable components, the ``ws`` argument needs to be
        included before them.

        :param path: the URL associated with the route.
        :param bp: the blueprint on which to register the route. If not given,
                   the route is attached directly to the Flask application
                   instance. When a blueprint is used, the application is
                   responsible for the blueprint's registration.
        :param kwargs: additional route options. See the Flask documentation
                       for the ``app.route`` decorator for details.
        """

        def decorator(f: Callable[..., None]) -> None:
            @wraps(f)
            def websocket_route(
                *args: Any, **kwargs: Any
            ) -> Response:  # pragma: no cover
                try:
                    ws = Server.accept(
                        request.environ,
                        **current_app.config.get("SOCK_SERVER_OPTIONS", {}),
                    )
                except OriginNotAllowed:
                    abort(401)
                try:
                    f(ws, *args, **kwargs)
                except ConnectionClosed:
                    pass
                try:
                    ws.close()
                except:  # noqa: E722
                    pass

                class WebSocketResponse(Response):
                    def __call__(self, *args: Any, **kwargs: Any) -> Any:
                        if ws.mode == "eventlet":
                            try:
                                from eventlet.wsgi import WSGI_LOCAL  # type: ignore

                                ALREADY_HANDLED = []  # type: ignore[var-annotated]
                            except ImportError:
                                from eventlet.wsgi import ALREADY_HANDLED  # type: ignore

                                WSGI_LOCAL = None

                            if hasattr(WSGI_LOCAL, "already_handled"):
                                WSGI_LOCAL.already_handled = True
                            return ALREADY_HANDLED
                        elif ws.mode == "gunicorn":
                            raise StopIteration()
                        elif ws.mode == "werkzeug":
                            return super().__call__(*args, **kwargs)
                        else:
                            return []

                return WebSocketResponse()

            kwargs["websocket"] = True
            if bp:
                bp.route(path, **kwargs)(websocket_route)
            elif self.app:
                self.app.route(path, **kwargs)(websocket_route)
            else:
                if self.bp is None:  # pragma: no branch
                    self.bp = Blueprint("__flask_sock", __name__)
                self.bp.route(path, **kwargs)(websocket_route)

        return decorator
