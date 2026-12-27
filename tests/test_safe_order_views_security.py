import asyncio
from types import SimpleNamespace

from app.handlers import safe_order_views


class CallbackQuery:
    def __init__(self):
        self.alert = None

    async def answer(self, text, show_alert=False):
        self.alert = (text, show_alert)


def test_unauthorized_user_cannot_open_admin_order_list(monkeypatch):
    monkeypatch.setattr(safe_order_views, "effective_role", lambda context, user_id: None)

    def database_must_not_be_opened(_context):
        raise AssertionError("unauthorized users must be rejected before database access")

    monkeypatch.setattr(safe_order_views, "_session", database_must_not_be_opened)
    query = CallbackQuery()
    update = SimpleNamespace(callback_query=query, effective_user=SimpleNamespace(id=999))
    context = SimpleNamespace(application=SimpleNamespace(bot_data={}))

    result = asyncio.run(safe_order_views.admin_orders_view(update, context, 0, "pending"))

    assert result == safe_order_views.END
    assert query.alert is not None
    assert query.alert[1] is True


def test_unauthorized_user_cannot_open_admin_order_detail(monkeypatch):
    monkeypatch.setattr(safe_order_views, "effective_role", lambda context, user_id: None)

    def database_must_not_be_opened(_context):
        raise AssertionError("unauthorized users must be rejected before database access")

    monkeypatch.setattr(safe_order_views, "_session", database_must_not_be_opened)
    query = CallbackQuery()
    update = SimpleNamespace(callback_query=query, effective_user=SimpleNamespace(id=999))
    context = SimpleNamespace(application=SimpleNamespace(bot_data={}))

    result = asyncio.run(safe_order_views.admin_order_view(update, context, 5001))

    assert result == safe_order_views.END
    assert query.alert is not None
    assert query.alert[1] is True
