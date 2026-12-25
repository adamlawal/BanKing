import pytest

import bank


@pytest.fixture(autouse=True)
def files(tmp_path, monkeypatch):
    monkeypatch.setattr(bank, "USERS_FILE", tmp_path / "users.csv")
    monkeypatch.setattr(bank, "TRANSACTIONS_FILE", tmp_path / "transactions.csv")
    bank.user_db.clear()
    for name in ("ada_l", "chidi"):
        assert bank.Users.signup(name, name, "secret", f"{name}@example.com", "Normal")


def test_login_works_after_a_restart_without_storing_the_password():
    assert "secret" not in bank.USERS_FILE.read_text()
    bank.load_users_from_csv()
    assert bank.Users.login("ada_l", "secret")
    assert not bank.Users.login("ada_l", "wrong")


def test_transfer_is_saved_once_per_user():
    assert bank.Users.transfer("ada_l", "chidi", 100)
    bank.load_users_from_csv()
    assert bank.user_db["ada_l"]["Balance"] == 49900
    assert bank.user_db["chidi"]["Balance"] == 50100
    assert len(bank.USERS_FILE.read_text().splitlines()) == 3


@pytest.mark.parametrize("amount", [0, -5, 50001, float("nan"), float("inf")])
def test_bad_amounts_are_refused(amount):
    assert not bank.Users.transfer("ada_l", "chidi", amount)


def test_cannot_transfer_to_yourself_or_reuse_a_username():
    assert not bank.Users.transfer("ada_l", "ada_l", 10)
    assert not bank.Users.signup("ada_l", "x", "y", "z", "Normal")
