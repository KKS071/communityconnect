"""Unit tests for the runtime settings and the processor wiring (final-milestone task 4).

Sources (expected values come only from these, never from app/ code):
- docs/design/S-6.md D20, D28 (FA-2), D29, D38 (FA-2) and its "Fake processor lifetime" note.
- docs/backend-design.md §6 (Runtime settings).

D38 / §6: PROCESSOR from COMMUNITYCONNECT_PROCESSOR, `stripe_test` (default) or `fake`; any
other value stops the app from starting. FAKE_DECLINED_TOKENS from
COMMUNITYCONNECT_FAKE_DECLINED_TOKENS, comma-separated, default `pm_card_chargeDeclined`.
DEMO_MODE from COMMUNITYCONNECT_DEMO_MODE, `true` or `1` turns it on, default off.
D28 (FA-2): when uvicorn loads `app.main:app` the processor is set once from these settings;
`create_app()` does not change it, so a processor a test installs is kept.
"""

import importlib

import pytest

from app import processor, settings

PROCESSOR_ENV = "COMMUNITYCONNECT_PROCESSOR"
DECLINED_ENV = "COMMUNITYCONNECT_FAKE_DECLINED_TOKENS"
DEMO_ENV = "COMMUNITYCONNECT_DEMO_MODE"
RUNTIME_ENV_VARS = (PROCESSOR_ENV, DECLINED_ENV, DEMO_ENV)

# Settings that existed before task 4 (S-1 D8, D16; S-6 D15; backend-design §6).
EXISTING_SETTINGS = (
    "REQUEST_CATEGORIES",
    "MAX_DESCRIPTION_CHARS",
    "RETRY_DELAY_DAYS",
    "MAX_PAYMENT_ATTEMPTS",
    "DATABASE_URL",
    "DATABASE_SCHEMA",
)


@pytest.fixture
def load_settings():
    """Reload app.settings under a given environment; restore env and module afterwards.

    Only the three runtime variables are touched. Unlisted ones are removed, so the
    defaults are read. Teardown undoes the env changes and reloads app.settings again,
    so later tests see the original module state. No other module is reloaded.
    """
    mp = pytest.MonkeyPatch()

    def load(env):
        for name in RUNTIME_ENV_VARS:
            mp.delenv(name, raising=False)
        for name, value in env.items():
            mp.setenv(name, value)
        return importlib.reload(settings)

    try:
        yield load
    finally:
        mp.undo()
        importlib.reload(settings)


@pytest.fixture
def restore_processor():
    """Keep the installed processor across the test, whatever the test installs."""
    previous = processor.get_processor()
    try:
        yield previous
    finally:
        processor.set_processor(previous)


# ---------------------------------------------------------------------------
# app/settings.py read from the environment (S-6 D38; backend-design §6)
# ---------------------------------------------------------------------------


def test_d38_defaults_when_env_unset(load_settings):
    """S-6 D38, §6: defaults are stripe_test, {pm_card_chargeDeclined} and DEMO_MODE off."""
    s = load_settings({})
    assert s.PROCESSOR == "stripe_test"
    assert s.FAKE_DECLINED_TOKENS == frozenset({"pm_card_chargeDeclined"})
    assert isinstance(s.FAKE_DECLINED_TOKENS, frozenset)
    assert s.DEMO_MODE is False


@pytest.mark.parametrize("value", ["fake", "stripe_test", "bogus", "", "FAKE"])
def test_d38_processor_read_from_env_as_given(load_settings, value):
    """S-6 D38, §6: PROCESSOR is COMMUNITYCONNECT_PROCESSOR, kept as given (checked in configure)."""
    s = load_settings({PROCESSOR_ENV: value})
    assert s.PROCESSOR == value


@pytest.mark.parametrize(
    "value, expected",
    [
        ("pm_card_chargeDeclined", frozenset({"pm_card_chargeDeclined"})),
        ("tok_a,tok_b", frozenset({"tok_a", "tok_b"})),
        ("a, b,,", frozenset({"a", "b"})),
        ("  tok_x  ", frozenset({"tok_x"})),
        ("", frozenset()),
    ],
)
def test_d38_fake_declined_tokens_comma_separated(load_settings, value, expected):
    """S-6 D38, §6: FAKE_DECLINED_TOKENS is a comma-separated list held as a frozenset."""
    s = load_settings({DECLINED_ENV: value})
    assert s.FAKE_DECLINED_TOKENS == expected
    assert isinstance(s.FAKE_DECLINED_TOKENS, frozenset)


@pytest.mark.parametrize("value", ["true", "1", "TRUE", "True"])
def test_d38_demo_mode_on(load_settings, value):
    """S-6 D38, §6: DEMO_MODE is on for `true` or `1` (case-insensitive `true`)."""
    s = load_settings({DEMO_ENV: value})
    assert s.DEMO_MODE is True


@pytest.mark.parametrize("value", ["false", "0", "", "yes", "on", "2"])
def test_d38_demo_mode_off_for_other_values(load_settings, value):
    """S-6 D38, §6: any value other than `true` or `1` leaves DEMO_MODE off."""
    s = load_settings({DEMO_ENV: value})
    assert s.DEMO_MODE is False


def test_d38_existing_settings_unchanged(load_settings):
    """§6: REQUEST_CATEGORIES, MAX_DESCRIPTION_CHARS, RETRY_DELAY_DAYS, MAX_PAYMENT_ATTEMPTS,
    DATABASE_URL and DATABASE_SCHEMA are not affected by the new runtime variables."""
    before = load_settings({})
    snapshot = {name: getattr(before, name) for name in EXISTING_SETTINGS}
    after = load_settings({PROCESSOR_ENV: "fake", DECLINED_ENV: "tok_a", DEMO_ENV: "true"})
    assert {name: getattr(after, name) for name in EXISTING_SETTINGS} == snapshot


# ---------------------------------------------------------------------------
# processor.configure_from_settings (S-6 D28 FA-2, D29, D38; §6)
# ---------------------------------------------------------------------------


def test_d38_configure_fake_installs_fake_processor_with_settings_tokens(
    monkeypatch, restore_processor
):
    """S-6 D38, D29, §6: PROCESSOR=fake installs a FakeProcessor declining FAKE_DECLINED_TOKENS,
    read from app.settings when configure_from_settings is called."""
    tokens = frozenset({"tok_decline_a", "tok_decline_b"})
    monkeypatch.setattr(settings, "PROCESSOR", "fake")
    monkeypatch.setattr(settings, "FAKE_DECLINED_TOKENS", tokens)
    processor.configure_from_settings()
    installed = processor.get_processor()
    assert isinstance(installed, processor.FakeProcessor)
    assert installed.declined_tokens == tokens


def test_d29_configured_fake_processor_starts_empty(monkeypatch, restore_processor):
    """S-6 D29, D38 "Fake processor lifetime": a FakeProcessor set from the settings starts with
    no stored calls (its results live only in the server process)."""
    monkeypatch.setattr(settings, "PROCESSOR", "fake")
    processor.configure_from_settings()
    installed = processor.get_processor()
    assert isinstance(installed, processor.FakeProcessor)
    assert installed.calls == []


def test_d38_configure_stripe_test_installs_stripe_test_processor(
    monkeypatch, restore_processor
):
    """S-6 D38, D28, D20, §6: PROCESSOR=stripe_test installs a StripeTestProcessor."""
    processor.set_processor(processor.FakeProcessor())
    monkeypatch.setattr(settings, "PROCESSOR", "stripe_test")
    processor.configure_from_settings()
    assert isinstance(processor.get_processor(), processor.StripeTestProcessor)


@pytest.mark.parametrize("value", ["bogus", "", "FAKE", "stripe", "Stripe_Test", " fake"])
def test_d38_configure_invalid_processor_raises_and_keeps_processor(
    monkeypatch, restore_processor, value
):
    """S-6 D38, §6: any value other than stripe_test or fake stops the app from starting
    (ValueError) and leaves the installed processor as it was."""
    sentinel = processor.FakeProcessor()
    processor.set_processor(sentinel)
    monkeypatch.setattr(settings, "PROCESSOR", value)
    with pytest.raises(ValueError):
        processor.configure_from_settings()
    assert processor.get_processor() is sentinel


# ---------------------------------------------------------------------------
# app.main wiring (S-6 D28 FA-2, D38)
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("configured", ["stripe_test", "fake"])
def test_d28_create_app_keeps_installed_processor(
    monkeypatch, db_schema, restore_processor, configured
):
    """S-6 D28 (FA-2): create_app() does not change the processor, so one a test installs is kept."""
    from app.main import create_app

    sentinel = processor.FakeProcessor()
    processor.set_processor(sentinel)
    monkeypatch.setattr(settings, "PROCESSOR", configured)
    create_app()
    assert processor.get_processor() is sentinel


def test_d28_uvicorn_app_configures_processor_from_settings(
    monkeypatch, db_schema, restore_processor
):
    """S-6 D28 (FA-2), D38: loading app.main:app sets the processor from the settings."""
    main = importlib.import_module("app.main")
    monkeypatch.setattr(main, "_app", None)
    monkeypatch.setattr(settings, "PROCESSOR", "fake")
    processor.set_processor(processor.StripeTestProcessor())
    built = main.app
    assert built is not None
    assert isinstance(processor.get_processor(), processor.FakeProcessor)


def test_d28_uvicorn_app_configures_processor_once(monkeypatch, db_schema, restore_processor):
    """S-6 D28 (FA-2): the processor is set once when app.main:app is loaded; a second access
    returns the same app and does not configure again, so a processor set later is kept."""
    main = importlib.import_module("app.main")
    monkeypatch.setattr(main, "_app", None)
    monkeypatch.setattr(settings, "PROCESSOR", "fake")
    calls = []
    original = processor.configure_from_settings

    def counting():
        calls.append(1)
        original()

    monkeypatch.setattr(processor, "configure_from_settings", counting)
    first = main.app
    assert calls == [1]
    sentinel = processor.FakeProcessor()
    processor.set_processor(sentinel)
    second = main.app
    assert second is first
    assert calls == [1]
    assert processor.get_processor() is sentinel


def test_d38_uvicorn_app_invalid_processor_stops_start(monkeypatch, db_schema, restore_processor):
    """S-6 D38: with an invalid PROCESSOR, loading app.main:app raises ValueError (the app does
    not start) and the installed processor is unchanged."""
    main = importlib.import_module("app.main")
    monkeypatch.setattr(main, "_app", None)
    monkeypatch.setattr(settings, "PROCESSOR", "bogus")
    sentinel = processor.FakeProcessor()
    processor.set_processor(sentinel)
    with pytest.raises(ValueError):
        main.app
    assert processor.get_processor() is sentinel
