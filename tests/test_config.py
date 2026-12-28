import pytest

from marketlens.config import ConfigError, load_settings


def test_defaults_are_used_when_nothing_is_set():
    settings = load_settings({})
    assert settings.db_port == 3306
    assert settings.request_delay == 1.0
    assert settings.base_url == "https://books.toscrape.com/"


def test_text_values_are_converted_to_numbers():
    settings = load_settings({"DB_PORT": "3307", "REQUEST_DELAY_SECONDS": "2.5"})
    assert settings.db_port == 3307
    assert settings.request_delay == 2.5


@pytest.mark.parametrize(
    "environ",
    [
        {"DB_PORT": "abc"},
        {"REQUEST_DELAY_SECONDS": "-1"},
        {"REQUEST_TIMEOUT_SECONDS": "0"},
    ],
)
def test_bad_values_are_rejected(environ):
    with pytest.raises(ConfigError):
        load_settings(environ)


def test_password_is_not_shown_when_printed():
    settings = load_settings({"DB_PASSWORD": "dummy-value"})
    assert "dummy-value" not in repr(settings)
