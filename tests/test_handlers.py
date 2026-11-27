import time
import pytest
from aeronet_core.handlers import BotHandlers, format_admin_notification
from aeronet_core.database import Database
from aeronet_core.models import ApplicationData
from aeronet_core.sheets import SheetsClient


@pytest.fixture
def handlers(tmp_path):
    db_path = str(tmp_path / "test.db")
    db = Database(db_path=db_path)
    db.init_db()
    sheets = SheetsClient()
    return BotHandlers(db=db, sheets=sheets)


def test_is_spam_debounce(handlers):
    user_id = 999
    # First click should not be throttled
    assert handlers._is_spam(user_id, cooldown=0.3) is False

    # Rapid second click (< 0.3s) must be throttled
    assert handlers._is_spam(user_id, cooldown=0.3) is True

    # After waiting longer than cooldown, should not be throttled
    time.sleep(0.35)
    assert handlers._is_spam(user_id, cooldown=0.3) is False


def test_format_admin_notification_escapes_html():
    app = ApplicationData(
        user_id=100,
        username="user_name",
        fio="Иван <script>",
        phone="+7 (900) 111-22-33",
        address="ул. Мира, д. 1 & 2",
        tariff="Скорость 300",
        comments="Код > 123",
        created_at="2026-09-19 20:00:00",
    )
    rendered = format_admin_notification(app)
    assert "&lt;script&gt;" in rendered
    assert "д. 1 &amp; 2" in rendered
    assert "Код &gt; 123" in rendered
    assert "(@user_name)" in rendered
