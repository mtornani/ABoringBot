"""Offline tests for the TED Actor code (no network: HTTP is faked)."""
import os, sys, datetime
import pytest
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "apify", "ted-eu-contract-awards-clean", "src"))
import ted  # noqa: E402


class Resp:
    def __init__(self, code, payload=None):
        self.status_code = code
        self._p = payload or {}

    def json(self):
        return self._p

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(f"{self.status_code}", response=self)


class Sess:
    def __init__(self, seq):
        self.seq, self.calls = list(seq), 0

    def post(self, *a, **k):
        self.calls += 1
        x = self.seq.pop(0)
        if isinstance(x, Exception):
            raise x
        return x


@pytest.fixture(autouse=True)
def nosleep(monkeypatch):
    monkeypatch.setattr(ted.time, "sleep", lambda s: None)


def test_post_retries_network_errors_then_succeeds():
    s = Sess([requests.ConnectionError("reset"), requests.Timeout("slow"), Resp(200, {"notices": []})])
    assert ted._post({}, session=s).status_code == 200
    assert s.calls == 3


def test_post_retries_429_and_5xx():
    s = Sess([Resp(429), Resp(503), Resp(200)])
    assert ted._post({}, session=s).status_code == 200


def test_post_gives_up_after_attempts_and_raises():
    s = Sess([Resp(500)] * 3)
    with pytest.raises(requests.HTTPError):
        ted._post({}, attempts=3, session=s)
    assert s.calls == 3


def test_post_does_not_retry_client_errors():
    s = Sess([Resp(400), Resp(200)])
    with pytest.raises(requests.HTTPError):
        ted._post({}, session=s)
    assert s.calls == 1


def notice(**kw):
    n = {"publication-number": "1-2026", "_c": "ITA", "_cpv": "45", "_retrieved_at": "2026-12-10T08:00:00+00:00",
         "buyer-name": {"ita": ["Comune di X"]}, "winner-name": {"ita": ["Ditta Y srl"]},
         "tender-value": ["900000"], "tender-value-cur": ["EUR"],
         "estimated-value-lot": ["1000000"], "estimated-value-cur-lot": ["EUR"],
         "BT-759-LotResult": ["4"], "BT-1451-Contract": ["2026-11-30+01:00"], "publication-date": "2026-12-01+01:00"}
    n.update(kw)
    return n


def test_clean_complete_row_has_discount_and_provenance():
    (r,) = ted.clean([notice()])
    assert r["completeness"] == "complete" and r["is_complete"]
    assert r["discount_pct"] == 10.0 and r["tenders_received"] == 4
    assert r["url"].endswith("/1-2026") and r["retrieved_at"] and r["source"] == ted.ATTRIBUTION and r["licence"] == ted.LICENCE
    assert r["award_date"] == "2026-11-30"


def test_clean_placeholder_values_are_nulled_and_flagged():
    (r,) = ted.clean([notice(**{"tender-value": ["1"], "BT-759-LotResult": ["-1"]})])
    assert r["awarded_value"] is None and r["tenders_received"] is None
    assert {"awarded_value_placeholder", "tenders_placeholder"} <= set(r["outlier_flags"])
    assert not r["is_complete"]


def test_clean_framework_agreement_has_no_discount():
    (r,) = ted.clean([notice(**{"framework-agreement-lot": ["fa-wo-rc"]})])
    assert r["framework_agreement"] and r["discount_pct"] is None and not r["is_complete"]


def test_clean_non_eur_is_not_converted():
    (r,) = ted.clean([notice(**{"tender-value-cur": ["PLN"], "estimated-value-cur-lot": ["PLN"]})])
    assert r["awarded_value"] == 900000.0 and r["awarded_value_eur"] is None and r["discount_pct"] is None


def test_clean_dedups_same_notice_across_cpv_queries():
    a, b = notice(), notice(_cpv="72")
    rows = ted.clean([a, b])
    assert len(rows) == 1 and rows[0]["cpv_division"] == ["45", "72"]


def test_clean_same_large_value_other_winner_is_flagged():
    a = notice(**{"tender-value": ["5000000"], "estimated-value-lot": ["6000000"]})
    b = notice(**{"publication-number": "2-2026", "tender-value": ["5000000"], "winner-name": {"ita": ["Altra spa"]}, "estimated-value-lot": ["6000000"]})
    rows = ted.clean([a, b])
    assert all("same_value_other_winner" in r["outlier_flags"] for r in rows)


def test_resolve_dates():
    t = datetime.date(2026, 12, 10)
    assert ted.resolve_dates({"lastNDays": 7}, today=t) == ("20261203", "20261210")
    assert ted.resolve_dates({"dateFrom": "2026-11-24", "dateTo": "2026-12-09"}) == ("20261124", "20261209")
    with pytest.raises(ValueError):
        ted.resolve_dates({"dateFrom": "2026-12-10", "dateTo": "2026-12-01"})


def test_run_rejects_bad_country_and_cpv():
    with pytest.raises(ValueError):
        ted.run({"countries": ["XX"]})
    with pytest.raises(ValueError):
        ted.run({"cpvPrefixes": ["4"]})
