import asyncio
from types import SimpleNamespace

from starlette.requests import Request

from app.main import create_web_app


class RecordingQueue:
    def __init__(self):
        self.items = []

    async def put(self, item):
        self.items.append(item)


def _request(path, body=b"", headers=()):
    async def receive():
        return {"type": "http.request", "body": body, "more_body": False}

    return Request(
        {
            "type": "http",
            "asgi": {"version": "3.0"},
            "http_version": "1.1",
            "method": "POST" if path == "/telegram" else "GET",
            "scheme": "http",
            "path": path,
            "raw_path": path.encode(),
            "query_string": b"",
            "headers": list(headers),
            "server": ("testserver", 80),
            "client": ("testclient", 12345),
            "root_path": "",
        },
        receive,
    )


def _route(app, path):
    return next(route for route in app.routes if getattr(route, "path", None) == path)


def test_webhook_fails_closed_when_secret_is_missing():
    application = SimpleNamespace(running=True, bot=object(), update_queue=RecordingQueue())
    settings = SimpleNamespace(webhook_secret=None, webhook_path="/telegram")
    app = create_web_app(application, settings)

    response = asyncio.run(_route(app, "/telegram").endpoint(_request("/telegram", b'{"update_id": 1}')))

    assert response.status_code == 503
    assert application.update_queue.items == []


def test_webhook_rejects_wrong_secret():
    application = SimpleNamespace(running=True, bot=object(), update_queue=RecordingQueue())
    settings = SimpleNamespace(webhook_secret="correct-secret", webhook_path="/telegram")
    app = create_web_app(application, settings)

    response = asyncio.run(
        _route(app, "/telegram").endpoint(
            _request("/telegram", b'{"update_id": 1}', [(b"x-telegram-bot-api-secret-token", b"wrong-secret")])
        )
    )

    assert response.status_code == 403
    assert application.update_queue.items == []


def test_webhook_accepts_valid_secret_and_queues_update():
    application = SimpleNamespace(running=True, bot=object(), update_queue=RecordingQueue())
    settings = SimpleNamespace(webhook_secret="correct-secret", webhook_path="/telegram")
    app = create_web_app(application, settings)

    response = asyncio.run(
        _route(app, "/telegram").endpoint(
            _request("/telegram", b'{"update_id": 1}', [(b"x-telegram-bot-api-secret-token", b"correct-secret")])
        )
    )

    assert response.status_code == 200
    assert len(application.update_queue.items) == 1


def test_health_endpoint_reports_not_ready_until_application_is_running():
    application = SimpleNamespace(running=False, bot=object(), update_queue=RecordingQueue())
    settings = SimpleNamespace(webhook_secret="correct-secret", webhook_path="/telegram")
    app = create_web_app(application, settings)

    response = asyncio.run(_route(app, "/health").endpoint(_request("/health")))

    assert response.status_code == 503
    assert response.body == b"not_ready"


def test_health_endpoint_reports_ready_when_application_is_running():
    application = SimpleNamespace(running=True, bot=object(), update_queue=RecordingQueue())
    settings = SimpleNamespace(webhook_secret="correct-secret", webhook_path="/telegram")
    app = create_web_app(application, settings)

    response = asyncio.run(_route(app, "/health").endpoint(_request("/health")))

    assert response.status_code == 200
    assert response.body == b"ok"
