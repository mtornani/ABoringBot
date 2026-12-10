"""Offline tests for ECB EUR conversion (HTTP is faked)."""
import datetime, json, os, sys
import pytest
import requests

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "apify", "ted-eu-contract-awards-clean", "src"))
import fx  # noqa: E402


def csv_for(pairs):
    head = "KEY,FREQ,CURRENCY,CURRENCY_DENOM,EXR_TYPE,EXR_SUFFIX,TIME_PERIOD,OBS_VALUE\n"
    return head + "".join(f"EXR.D.PLN.EUR.SP00.A,D,PLN,EUR,SP00,A,{d},{v}\n" for d, v in pairs)


class Resp:
    def __init__(self, code, text=""):
        self.status_code, self.text = code, text

    def raise_for_status(self):
        if self.status_code >= 400:
            raise requests.HTTPError(str(self.status_code))


class Sess:
    def __init__(self, seq):
        self.seq, self.calls = list(seq), 0

    def get(self, *a, **k):
        self.calls += 1
        x = self.seq.pop(0)
        if isinstance(x, Exception):
            raise x
        return x


RATES = [("2026-11-27", "4.4678"), ("2026-11-30", "4.474")]  # Fri 27, Mon 30: weekend has no rate


def rates(tmp_path, seq):
    return fx.EcbRates(cache_dir=str(tmp_path), session=Sess(seq), pause=0, today=datetime.date(2026, 12, 10))


def test_exact_day(tmp_path):
    fxr = rates(tmp_path, [Resp(200, csv_for(RATES))])
    assert fxr.rate("PLN", "2026-11-30") == (4.474, "2026-11-30")


def test_weekend_uses_previous_working_day(tmp_path):
    fxr = rates(tmp_path, [Resp(200, csv_for(RATES))])
    assert fxr.rate("PLN", "2026-11-29") == (4.4678, "2026-11-27")  # Sunday -> Friday


def test_gap_longer_than_limit_is_not_used(tmp_path):
    fxr = rates(tmp_path, [Resp(200, csv_for([("2026-11-10", "4.4")]))])
    assert fxr.rate("PLN", "2026-11-29") == (None, None)


def test_eur_is_identity_without_request(tmp_path):
    fxr = rates(tmp_path, [])
    assert fxr.rate("EUR", "2026-11-29") == (1.0, "2026-11-29")


def test_cache_avoids_second_request_and_survives_new_instance(tmp_path):
    s = Sess([Resp(200, csv_for(RATES))])
    a = fx.EcbRates(cache_dir=str(tmp_path), session=s, pause=0, today=datetime.date(2026, 12, 10))
    a.rate("PLN", "2026-11-30")
    b = fx.EcbRates(cache_dir=str(tmp_path), session=s, pause=0, today=datetime.date(2026, 12, 10))
    assert b.rate("PLN", "2026-11-29") == (4.4678, "2026-11-27")
    assert s.calls == 1
    assert os.path.exists(os.path.join(str(tmp_path), "PLN.json"))


def test_network_error_is_retried_then_gives_none(tmp_path):
    s = Sess([requests.ConnectionError("x"), requests.Timeout("y"), requests.ConnectionError("z")])
    fxr = fx.EcbRates(cache_dir=str(tmp_path), session=s, pause=0, today=datetime.date(2026, 12, 10))
    assert fxr.rate("PLN", "2026-11-30") == (None, None)
    assert s.calls == 3 and fxr.stats["errors"] == 1


def test_unknown_currency_404(tmp_path):
    fxr = rates(tmp_path, [Resp(404)])
    assert fxr.rate("XXX", "2026-11-30") == (None, None)


def row(**kw):
    r = dict(notice_id="1-2026", winner="Firma", awarded_value=4_474_000.0, awarded_currency="PLN", awarded_value_eur=None,
             estimated_value=5_000_000.0, estimated_currency="PLN", estimated_value_eur=None, discount_pct=None,
             tenders_received=3, award_date="2026-11-30", publication_date="2026-12-02", framework_agreement=False,
             completeness="partial", is_complete=False, outlier=False, outlier_flags=[])
    r.update(kw)
    return r


def test_convert_row_keeps_original_and_records_rate(tmp_path):
    fxr = rates(tmp_path, [Resp(200, csv_for(RATES))])
    (r,) = fx.convert_rows([row()], fxr)
    assert r["awarded_value"] == 4_474_000.0 and r["awarded_currency"] == "PLN"
    assert r["awarded_value_eur"] == 1_000_000.0
    assert r["estimated_value_eur"] == round(5_000_000 / 4.474, 2)
    assert r["fx_rate"] == 4.474 and r["fx_rate_date"] == "2026-11-30"
    assert "ECB" in r["fx_source"] and r["fx_date_basis"] == "award_date"
    assert r["discount_pct"] == round(100 * (r["estimated_value_eur"] - 1_000_000) / r["estimated_value_eur"], 1)
    assert r["is_complete"] and r["completeness"] == "complete"


def test_convert_uses_publication_date_when_no_award_date(tmp_path):
    fxr = rates(tmp_path, [Resp(200, csv_for(RATES))])
    (r,) = fx.convert_rows([row(award_date=None, publication_date="2026-11-30")], fxr)
    assert r["fx_date_basis"] == "publication_date" and "fx_date_is_publication_date" in r["outlier_flags"]


def test_no_rate_leaves_eur_null_and_flags(tmp_path):
    fxr = rates(tmp_path, [Resp(404)])
    (r,) = fx.convert_rows([row(awarded_currency="XXX", estimated_currency="XXX")], fxr)
    assert r["awarded_value_eur"] is None and not r["is_complete"]
    assert "fx_rate_unavailable_awarded" in r["outlier_flags"]


def test_eur_rows_are_untouched(tmp_path):
    fxr = rates(tmp_path, [])
    r0 = row(awarded_currency="EUR", awarded_value_eur=900.0, estimated_currency="EUR", estimated_value_eur=1000.0,
             discount_pct=10.0, completeness="complete", is_complete=True)
    (r,) = fx.convert_rows([dict(r0)], fxr)
    assert r["awarded_value_eur"] == 900.0 and r["discount_pct"] == 10.0 and r["fx_rate"] is None


def test_framework_stays_incomplete_after_conversion(tmp_path):
    fxr = rates(tmp_path, [Resp(200, csv_for(RATES))])
    (r,) = fx.convert_rows([row(framework_agreement=True)], fxr)
    assert r["awarded_value_eur"] is not None and not r["is_complete"] and r["discount_pct"] is None
