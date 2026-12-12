import asyncio

import pytest

from pytp357s import fetcher


ADDRESS = "F9:84:14:CB:2A:AA"


@pytest.mark.parametrize(
    ("error", "expected_message"),
    [
        (TimeoutError(), "TimeoutError: TimeoutError()"),
        (RuntimeError("GATT failure"), "GATT failure"),
    ],
)
def test_history_fetch_preserves_exception_details(
    monkeypatch,
    error,
    expected_message,
):
    async def fake_ble_fetch_history(*_args, **_kwargs):
        try:
            raise error
        except Exception as exc:
            return {ADDRESS: exc}

    monkeypatch.setattr(
        fetcher.protocol,
        "ble_fetch_history",
        fake_ble_fetch_history,
    )

    results = asyncio.run(
        fetcher.process_devices(
            devices={"hall": {"mac": ADDRESS}},
            live=False,
            db_path=None,
            incremental=False,
            count=1,
            overlap=0,
            timeout=1,
            scan_timeout=1,
            parallelism=1,
            force=False,
            max_fetch_count=1,
        )
    )

    result = results["hall"]

    assert result.status == "error"
    assert result.message == expected_message

    assert result.extra["exception_type"] == type(error).__name__
    assert result.extra["exception_repr"] == repr(error)
    assert "fake_ble_fetch_history" in result.extra["exception_traceback"]