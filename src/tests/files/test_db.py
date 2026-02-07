import pytest
from sqlalchemy.orm import sessionmaker

from src.tests.files.SET.change_to_debug import debug_settings
from src.clients.tg_bot.databases.database import Base, engine
from src.clients.tg_bot.databases.work_with_db_get_put_user import (add_user_phone,
                                                                    update_user_phone,
                                                                    get_user_by_phone,
                                                                    get_user_by_id)


def test_change_to_test(db_session):
    assert debug_settings


@pytest.fixture(scope="module", autouse=True)
def setup_db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(engine)


@pytest.fixture
def db_session():
    session = sessionmaker(bind=engine)()
    try:
        yield session
    finally:
        session.close()


def test_add_and_get_user(db_session):
    add_user_phone(db_session, 1, "+79991234567")
    user = get_user_by_id(db_session, 1)

    assert user is not None
    assert user.phone == "+79991234567"


def test_get_user_by_phone(db_session):
    add_user_phone(db_session, 2, "+79997654321")
    user = get_user_by_phone(db_session, "+79997654321")

    assert user is not None
    assert user.user_id == 2


def test_unique_user_id(db_session):
    add_user_phone(db_session, 3, "+79990001122")
    # Попытка добавить того же user_id
    from sqlalchemy.exc import IntegrityError
    import pytest

    with pytest.raises(IntegrityError):
        add_user_phone(db_session, 3, "+79998887766")
    db_session.rollback()


def test_unique_phone(db_session):
    add_user_phone(db_session, 4, "+79995554433")
    from sqlalchemy.exc import IntegrityError
    import pytest

    with pytest.raises(IntegrityError):
        add_user_phone(db_session, 5, "+79995554433")
    db_session.rollback()


def test_update_user_phone(db_session):
    add_user_phone(db_session, 10, "+79990000000")
    update_user_phone(db_session, 10, "+79991111111")

    user = get_user_by_id(db_session, 10)
    assert user.phone == "+79991111111"


def test_update_nonexistent_user(db_session):
    update_user_phone(db_session, 9999, "+70000000000")
    user = get_user_by_id(db_session, 9999)
    assert user is None


def test_get_nonexistent_user(db_session):
    user = get_user_by_id(db_session, 888)
    assert user is None


def test_get_nonexistent_phone(db_session):
    user = get_user_by_phone(db_session, "+70000000001")
    assert user is None


def test_bulk_insert(db_session):
    for i in range(100):
        add_user_phone(db_session, 1000 + i, f"+7999{1000000 + i}")

    # Формируем правильный номер, который реально добавился
    expected_phone = f"+7999{1000000 + 50}"  # i=50
    user = get_user_by_id(db_session, 1050)
    assert user.phone == expected_phone


def test_phone_format(db_session):
    import pytest
    with pytest.raises(ValueError):
        add_user_phone(db_session, 2000, "12345")  # некорректный номер


def test_created_at_auto_set(db_session):
    add_user_phone(db_session, 20, "+79993334455")
    user = get_user_by_id(db_session, 20)

    assert user.created_at is not None
    from datetime import datetime
    assert isinstance(user.created_at, datetime)

    now = datetime.utcnow()
    delta = now - user.created_at
    assert abs(delta.total_seconds()) < 5
