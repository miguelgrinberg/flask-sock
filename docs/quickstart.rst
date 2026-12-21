Installation
------------

::

    pip install flask-sock

Configuration
-------------

The only configuration option is ``SOCK_SERVER_OPTIONS``. If this option is
present in the application instance's ``config`` object, it must be a
dictionary with configuration options for the WebSocket server. Notable
options include:

- ``ping_interval``: Send ping packets to clients at the requested interval in
  seconds. Set to ``None`` (the default) to disable ping/pong logic. Enable to
  prevent disconnections when the line is idle for a certain amount of time, or
  to detect unresponsive clients and disconnect them. A recommended interval is
  25 seconds.
- ``max_message_size``: The maximum size allowed for a message, in bytes, or
  ``None`` for no limit. The default is ``None``.
- ``cors_allowed_origins``: The list of origins that are allowed to connect to
  this server. The default is to only allow connections from the same origin.
  To allow connections from all origins, set to `'*'`. To allow connections
  from one or more specific origins, set to a list of the allowed origins.
- ``cors_trust_forwarded_headers``: If ``cors_allowed_origins`` is not set,
  a value of ``True`` indicates that the ``X-Forwarded-Host`` and
  ``X-Forwarded-Proto`` headers are set by a trusted reverse proxy and can be
  used in the check for same origin. A value of ``False`` (the default)
  prevents the use of these headers. This option is not used when
  ``cors_allowed_origin`` is set to any value other than the default of
  ``None``.

Example::

    app.config['SOCK_SERVER_OPTIONS'] = {
        'ping_interval': 25,
        'cors_allowed_origins': ['https://example.com', 'https://other.com'],
    }

The complete list of available options is documented in the constructor of the
`simple_websocket.Server <https://simple-websocket.readthedocs.io/en/latest/api.html#the-server-class>`_
class.

Example
-------

::

    from flask import Flask
    from flask_sock import Sock

    app = Flask(__name__)
    sock = Sock(app)


    @sock.route('/echo')
    def echo(ws):
        while True:
            data = ws.receive()
            ws.send(data)
