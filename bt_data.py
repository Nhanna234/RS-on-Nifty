"""
Data layer for the backtest (no Streamlit imports, so it can be tested on its own).
Adapted from the EMA-Reclaim app's data.py.

* Stock prices : Yahoo Finance daily OHLC, split + dividend adjusted, kept in a per-symbol
                 store on disk. Every index shares the same downloads and a refresh only
                 fetches the last few days. If Yahoo re-adjusts history (new split or
                 dividend) the symbol is downloaded again.
* RS index     : Nifty 50 price index (^NSEI) from Yahoo, the same series the screener uses;
                 the S&P 500 (^GSPC) for US universes.
* Benchmark    : Nifty 50 Total Return Index from niftyindices.com; the Nifty 50 price
                 index (niftyindices, then Yahoo) if the TRI cannot be fetched.
                 US universes: S&P 500 Total Return Index (^SP500TR), else the S&P 500 price index.

Markets: "IN" (NSE, Indian time) and "US" (Nasdaq, New York time). Every clock function takes
the market, because a US trading day ends at a different moment from an Indian one.
"""

from __future__ import annotations

import json
import os
import pickle
import threading
import time
from datetime import date, datetime, timedelta, timezone
from urllib.parse import quote
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import requests

IST = timezone(timedelta(hours=5, minutes=30))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
NI_BASE = "https://www.niftyindices.com"
DATA_START = "2010-01-01"           # earliest daily data kept; backtests can start from 2012
EARLIEST_START = "2012-01"
FIELDS = ("Open", "High", "Low", "Close")
SESSION_CUTOFF_IST = (17, 0)        # after 5 pm IST the day's prices count as final
SESSION_CUTOFF_US = (20, 0)         # US stocks: after 8 pm New York time (about 6:30 am IST next day)
REFETCH_MINUTES = 20                # a stock missing the latest close is asked again after this long
LATE_SHARE = 0.5                    # if at least this share of stocks lack the latest close, the day is treated as
LATE_PROBE = 5                      # a holiday or not yet published: only this many are asked, until one has it
GAP_WINDOW_DAYS = 20                # a stock missing a trading day in this many days before the latest close is fetched again
GAP_SHARE = 0.25                    # a date counts as a trading day when at least this share of stocks have a price on it
GAP_MIN_STOCKS = 20                 # the gap check needs at least this many stocks to know the trading days
MARKET_CLOCK = {"IN": (IST, SESSION_CUTOFF_IST), "US": (ZoneInfo("America/New_York"), SESSION_CUTOFF_US)}
US_BENCH_TRI = "^SP500TR"           # S&P 500 Total Return Index on Yahoo
US_BENCH_PRICE = "^GSPC"            # S&P 500 price index on Yahoo (fallback benchmark, and the US RS index)


# ════════════════════════════════════════════════════════════════════ time
def now_ist() -> datetime:
    """The one clock the backtest uses (kept in one place so it can be tested at chosen times)."""
    return datetime.now(IST)


def market_now(market: str = "IN", now: datetime | None = None) -> datetime:
    """The time now on the market's own clock (IST for India, New York time for the US)."""
    return (now or now_ist()).astimezone(MARKET_CLOCK[market][0])


def last_cutoff(now: datetime | None = None, market: str = "IN") -> datetime:
    """Most recent weekday cutoff that has passed (5 pm IST in India, 8 pm New York time in the US);
    prices fetched before it are stale."""
    tz, cut = MARKET_CLOCK[market]
    now = market_now(market, now)
    d = now.date()
    if (now.hour, now.minute) < cut:
        d -= timedelta(days=1)
    while d.weekday() >= 5:
        d -= timedelta(days=1)
    return datetime(d.year, d.month, d.day, *cut, tzinfo=tz)


def last_completed_month(now: datetime | None = None, market: str = "IN") -> pd.Period:
    """The current month once the cutoff has passed on its last weekday (no trading day is left in it);
    otherwise the previous month. Dates and times are on the market's own clock. A month that ends on
    a market holiday completes a day late here, which is safe."""
    cut = MARKET_CLOCK[market][1]
    now = market_now(market, now)
    p = pd.Period(now.date(), "M")
    last_weekday = p.end_time.normalize()
    while last_weekday.weekday() >= 5:
        last_weekday -= pd.Timedelta(days=1)
    today = pd.Timestamp(now.date())
    if today > last_weekday or (today == last_weekday and (now.hour, now.minute) >= cut):
        return p
    return p - 1


def running_month(now: datetime | None = None, market: str = "IN") -> pd.Period:
    """The calendar month on the market's own clock."""
    return pd.Period(market_now(market, now).date(), "M")


def last_session_date(now: datetime | None = None, market: str = "IN"):
    """The most recent weekday whose closing prices should be available (market holidays aside)."""
    return last_cutoff(now, market).date()


# ═══════════════════════════════════════════════════════════════ prices
def _clean(s) -> str:
    s = str(s).strip().upper()
    return s[:-3] if s.endswith(".NS") else s


def _yf_download(tickers: list[str], start: str) -> dict[str, pd.DataFrame]:
    """One yfinance call for a batch. Returns {SYMBOL: OHLC frame} for tickers with data."""
    import yfinance as yf
    raw = yf.download(tickers, start=start, auto_adjust=True, actions=False,
                      progress=False, threads=True, group_by="column")
    out = {}
    if raw is None or raw.empty:
        return out
    if not isinstance(raw.columns, pd.MultiIndex):        # single ticker, flat columns
        raw.columns = pd.MultiIndex.from_product([raw.columns, tickers[:1]])
    raw.index = pd.to_datetime(raw.index).tz_localize(None).normalize()
    lvl = 1 if set(FIELDS) & set(raw.columns.get_level_values(0)) else 0
    for t in tickers:
        try:
            df = raw.xs(t, level=lvl, axis=1)
        except KeyError:
            continue
        df = df.reindex(columns=list(FIELDS)).dropna(how="all", subset=["Close"])
        if len(df):
            out[_clean(t)] = df.astype("float64")
    return out


class PriceStore:
    """Per-symbol daily OHLC cache (memory + disk), shared by every index and every user."""

    def __init__(self, cache_dir: str, downloader=None, batch: int = 50, pause: float = 1.0,
                 suffix: str = ".NS", market: str | None = None):
        """suffix: added to each symbol for Yahoo (".NS" for NSE stocks, "" for US stocks).
        market: "IN" or "US" (whose closing time decides when a day's prices are final); from the suffix if not given."""
        self.suffix = suffix
        self.market = market or ("US" if suffix == "" else "IN")
        self.dir = cache_dir
        os.makedirs(cache_dir, exist_ok=True)
        self.lock = threading.Lock()
        self.mem: dict[str, dict] = {}
        self.downloader = downloader or (lambda tickers, start: _yf_download(tickers, start))
        self.batch = batch
        self.pause = pause
        self._probe_after: dict = {}        # latest close -> when to ask a few stocks for it again

    def _path(self, sym: str) -> str:
        return os.path.join(self.dir, quote(sym, safe="") + ".pkl")

    def _settled(self, df: pd.DataFrame, fetched: datetime) -> pd.DataFrame:
        """Only days whose prices were final when they were fetched: a fetch during market hours (before the
        cutoff) gets a half-day row for today, which would otherwise be kept as if it were the day's close."""
        if df.empty:
            return df
        done = pd.Timestamp(last_session_date(fetched, self.market))
        return df[df.index <= done] if df.index.max() > done else df

    def _get(self, sym: str) -> dict | None:
        if sym in self.mem:
            return self.mem[sym]
        p = self._path(sym)
        if os.path.exists(p):
            try:
                with open(p, "rb") as fh:
                    rec = pickle.load(fh)
                rec["df"] = self._settled(rec["df"], rec["fetched"])     # files from older code may hold a half day
                self.mem[sym] = rec
                return rec
            except Exception:  # noqa: BLE001
                return None
        return None

    def _put(self, sym: str, df: pd.DataFrame, fetched: datetime):
        df = df[~df.index.duplicated(keep="last")].sort_index()
        df = self._settled(df, fetched)
        rec = {"df": df.astype("float32"), "fetched": fetched}
        self.mem[sym] = rec
        try:
            with open(self._path(sym), "wb") as fh:
                pickle.dump(rec, fh, protocol=pickle.HIGHEST_PROTOCOL)
        except Exception:  # noqa: BLE001
            pass

    def plan(self, symbols, fresh_after: datetime, need_date=None) -> tuple[list, list]:
        """need_date: the latest session whose close should be present. A stock still trading recently
        but missing that close (Yahoo had not published it at the last fetch) is fetched again,
        at most every 20 minutes."""
        full, stale, late = self._plan(symbols, fresh_after, need_date)
        return full, stale + late

    def gaps(self, symbols, need_date) -> dict:
        """Stocks missing a trading day in the GAP_WINDOW_DAYS before need_date although they have prices after it
        (Yahoo sometimes leaves out a day for some stocks and adds it later). Trading days are the dates on which
        at least GAP_SHARE of the stocks have a price. Returns {symbol: [missing dates]}."""
        need = pd.Timestamp(need_date)
        lo = need - pd.Timedelta(days=GAP_WINDOW_DAYS)
        dates, n, recent = {}, 0, {}
        for s in symbols:
            rec = self._get(s)
            if rec is None or rec["df"].empty:
                continue
            idx = rec["df"].index
            win = idx[(idx >= lo) & (idx <= need)]
            if len(win):
                n += 1
                recent[s] = idx
                for d in win:
                    dates[d] = dates.get(d, 0) + 1
        if n < GAP_MIN_STOCKS:
            return {}
        sessions = sorted(d for d, c in dates.items() if c >= GAP_SHARE * n)
        out = {}
        for s, idx in recent.items():
            have = set(idx[idx >= lo])
            last = idx.max()
            miss = [d for d in sessions if d not in have and idx.min() < d < last]
            if miss:
                out[s] = miss
        return out

    def missing_close(self, symbols, month: pd.Period) -> tuple:
        """The last trading day of `month` (the latest date in it on which at least GAP_SHARE of the stocks have
        a price) and the stocks with prices in that month but none on that day: their month-end close is wrong."""
        lasts = {}
        for s in symbols:
            rec = self._get(s)
            if rec is None or rec["df"].empty:
                continue
            idx = rec["df"].index
            inm = idx[(idx >= month.start_time) & (idx <= month.end_time)]
            if len(inm):
                lasts[s] = (inm.max(), set(inm))
        if len(lasts) < GAP_MIN_STOCKS:
            return None, []
        count = {}
        for _, days in lasts.values():
            for d in days:
                count[d] = count.get(d, 0) + 1
        sessions = [d for d, c in count.items() if c >= GAP_SHARE * len(lasts)]
        if not sessions:
            return None, []
        last_day = max(sessions)
        return last_day, sorted(s for s, (_, days) in lasts.items() if last_day not in days)

    def _plan(self, symbols, fresh_after: datetime, need_date=None) -> tuple[list, list, list]:
        """(never fetched or empty and old, fetched before the cutoff, fetched since but missing need_date).
        A stock fetched since the cutoff but missing a recent trading day in the middle (see gaps) counts as late."""
        full, stale, late = [], [], []
        now = now_ist()
        need = pd.Timestamp(need_date) if need_date is not None else None
        for s in symbols:
            rec = self._get(s)
            if rec is None or rec["df"].empty:
                if rec is None or rec["fetched"] < fresh_after:
                    full.append(s)
            elif rec["fetched"] < fresh_after:
                stale.append(s)
            elif need is not None:
                last = rec["df"].index.max()
                if need - pd.Timedelta(days=10) <= last < need and rec["fetched"] < now - timedelta(minutes=REFETCH_MINUTES):
                    late.append(s)
        if need is not None:
            taken = set(full) | set(stale) | set(late)
            for s in self.gaps(symbols, need):
                rec = self._get(s)
                if s not in taken and rec["fetched"] < now - timedelta(minutes=REFETCH_MINUTES):
                    late.append(s)
        return full, stale, late

    def _fetch(self, syms: list[str], start: str, progress=None, done0=0, total=1) -> dict:
        got = {}
        for i in range(0, len(syms), self.batch):
            chunk = syms[i:i + self.batch]
            for attempt in range(3):
                try:
                    got.update(self.downloader([f"{s}{self.suffix}" for s in chunk], start))
                    break
                except Exception:  # noqa: BLE001
                    time.sleep(self.pause * (attempt + 2))
            if progress:
                progress(done0 + min(i + self.batch, len(syms)), total)
            time.sleep(self.pause)
        missing = [s for s in syms if s not in got]
        if missing and len(missing) < len(syms):            # one slower retry for gaps
            time.sleep(self.pause * 3)
            for i in range(0, len(missing), 20):
                try:
                    got.update(self.downloader([f"{s}{self.suffix}" for s in missing[i:i + 20]], start))
                except Exception:  # noqa: BLE001
                    pass
                time.sleep(self.pause)
        return got

    def update(self, symbols, fresh_after: datetime, progress=None, need_date=None) -> dict:
        """Bring `symbols` up to date. Returns counts for display."""
        with self.lock:
            full, stale, late = self._plan(symbols, fresh_after, need_date)
            now = now_ist()
            redo = []
            # stocks missing a day in the middle (see gaps): refreshed from before the missing day. If many lack it,
            # Yahoo probably still lacks it: ask a few first, and the rest only once one of them has it.
            gap_map = self.gaps(symbols, need_date) if need_date is not None else {}
            late_gap = [s for s in late if s in gap_map]
            late = [s for s in late if s not in gap_map]
            gap_go = []
            if late_gap:
                since = min(min(gap_map[s]) for s in late_gap)
                key = ("gap", pd.Timestamp(need_date))
                if len(late_gap) <= LATE_PROBE:
                    gap_go = late_gap
                elif now >= self._probe_after.get(key, now):
                    probe = late_gap[:LATE_PROBE]
                    redo += self._refresh(probe, now, since=since)
                    if any(set(gap_map[s]) <= set(self._get(s)["df"].index) for s in probe if self._get(s) is not None):
                        gap_go = late_gap[LATE_PROBE:]
                    else:
                        self._probe_after[key] = now + timedelta(minutes=REFETCH_MINUTES)
            if late:
                recent = sum(1 for s in symbols if (r := self._get(s)) is not None and not r["df"].empty
                             and r["df"].index.max() >= pd.Timestamp(need_date) - pd.Timedelta(days=10))
                if len(late) >= max(LATE_PROBE + 1, LATE_SHARE * recent):
                    # most stocks lack the latest close: a market holiday, or Yahoo has not published it yet.
                    # Ask a few; only if they have it now, ask the rest (instead of every stock every 20 minutes).
                    key = pd.Timestamp(need_date)
                    if now >= self._probe_after.get(key, now):
                        probe = late[:LATE_PROBE]
                        redo += self._refresh(probe, now)
                        if any(self._get(s)["df"].index.max() >= key for s in probe if self._get(s) is not None):
                            stale += late[LATE_PROBE:]
                        else:
                            self._probe_after[key] = now + timedelta(minutes=REFETCH_MINUTES)
                else:
                    stale += late
            stats = {"full": len(full), "refreshed": len(stale) + len(gap_go), "re-downloaded": 0, "failed": [],
                     "gaps": len(late_gap)}
            total = len(full) + len(stale) + len(gap_go)
            if gap_go:
                redo += self._refresh(gap_go, now, progress, total, since=min(min(gap_map[s]) for s in gap_go))
            if total == 0 and not redo:
                return stats
            cutoff_old = pd.Timestamp(now.date()) - pd.Timedelta(days=40)
            old = [s for s in stale if self._get(s)["df"].index.max() < cutoff_old]
            stale = [s for s in stale if s not in old]
            full = full + old
            stale_gaps = [min(gap_map[s]) for s in stale if s in gap_map]
            redo += self._refresh(stale, now, progress, total, since=min(stale_gaps) if stale_gaps else None)
            full_all = full + redo
            stats["re-downloaded"] = len(redo)
            if full_all:
                got = self._fetch(full_all, DATA_START, progress, len(stale), total + len(redo))
                for s in full_all:
                    df = got.get(s)
                    if df is None or df.empty:
                        stats["failed"].append(s)
                        if self._get(s) is None:
                            self._put(s, pd.DataFrame(columns=list(FIELDS), dtype="float64"), now)
                    else:
                        self._put(s, df, now)
            return stats

    def _refresh(self, stale, now, progress=None, total=None, since=None) -> list:
        """Adds the latest days to stocks already stored (and, with `since`, every day from a little before that
        date, to fill a gap). Returns the stocks whose history Yahoo re-adjusted (they need a full download)."""
        redo = []
        if not stale:
            return redo
        last = min(self._get(s)["df"].index.max() for s in stale)
        first = last - timedelta(days=12)
        if since is not None:
            first = min(first, pd.Timestamp(since) - timedelta(days=5))
        start = first.strftime("%Y-%m-%d")
        got = self._fetch(stale, start, progress, 0, total or len(stale))
        for s in stale:
            prev = self._get(s)["df"]
            new = got.get(s)
            if new is None or new.empty:
                self._put(s, prev, now)              # nothing new (holiday): keep
                continue
            common = prev.index.intersection(new.index)[:-1]     # the newest shared day may have been revised
            if len(common):
                ratio = (new.loc[common, "Close"] / prev.loc[common, "Close"].astype("float64")).dropna()
                if len(ratio) and (ratio - 1).abs().max() > 0.002:
                    redo.append(s)                    # Yahoo re-adjusted history
                    continue
            self._put(s, pd.concat([prev.astype("float64"), new]), now)
        return redo

    def last_date(self, symbols):
        """Latest date with a price across `symbols`."""
        dates = [rec["df"].index.max() for s in symbols
                 if (rec := self._get(s)) is not None and not rec["df"].empty]
        return max(dates) if dates else None

    def panel(self, symbols) -> dict[str, pd.DataFrame]:
        """{field: DataFrame(date x symbol)} for the symbols that have data."""
        frames = {}
        for s in symbols:
            rec = self._get(s)
            if rec is not None and not rec["df"].empty:
                frames[s] = rec["df"]
        if not frames:
            raise RuntimeError("No price data is available for this universe.")
        return {f: pd.concat({s: df[f] for s, df in frames.items()}, axis=1).sort_index().astype("float64")
                for f in FIELDS}


# ═══════════════════════════════════════════════════════════ index series
def _ni_session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
    try:
        s.get(f"{NI_BASE}/reports/historical-data", timeout=15)
    except requests.RequestException:
        pass
    return s


def _ni_rows(s: requests.Session, endpoints: list[str], api_name: str, start: date, end: date) -> list[dict]:
    cinfo = (f"{{'name':'{api_name}','startDate':'{start:%d-%b-%Y}',"
             f"'endDate':'{end:%d-%b-%Y}','indexName':'{api_name}'}}")
    last_err = None
    for ep in endpoints:
        try:
            r = s.post(ep, data=json.dumps({"cinfo": cinfo}), timeout=30,
                       headers={"Content-Type": "application/json; charset=utf-8",
                                "Accept": "application/json, text/javascript, */*; q=0.01",
                                "X-Requested-With": "XMLHttpRequest", "Origin": NI_BASE,
                                "Referer": f"{NI_BASE}/reports/historical-data"})
            r.raise_for_status()
            txt = r.text.strip()
            if not txt.startswith(("[", "{")):
                raise ValueError("non-JSON response (blocked or changed)")
            data = json.loads(txt)
            if isinstance(data, dict):
                data = data.get("d", [])
                data = json.loads(data) if isinstance(data, str) else data
            return data
        except Exception as e:  # noqa: BLE001
            last_err = e
    raise RuntimeError(f"niftyindices failed: {last_err}")


def _rows_to_series(rows: list[dict], kind: str) -> pd.Series:
    df = pd.DataFrame(rows)
    if df.empty:
        raise ValueError("no rows")
    dcol = next(c for c in df.columns if "date" in c.lower())
    if kind == "TRI":
        vcol = next(c for c in df.columns if "totalreturn" in c.lower().replace(" ", "")
                    or c.upper() in ("TRI", "TOTAL RETURNS INDEX"))
    else:
        vcol = next(c for c in df.columns if c.upper() == "CLOSE")
    dates = pd.to_datetime(df[dcol], format="mixed", dayfirst=True, errors="coerce")
    ser = pd.to_numeric(df[vcol].astype(str).str.replace(",", ""), errors="coerce")
    ser.index = dates
    ser = ser[ser.index.notna()].sort_index()
    return ser[~ser.index.duplicated(keep="last")].dropna()


def fetch_index_niftyindices(api_name: str, start: date, end: date, kind: str) -> pd.Series:
    eps = ([f"{NI_BASE}/BackPage/getTotalReturnIndexString", f"{NI_BASE}/Backpage.aspx/getTotalReturnIndexString"]
           if kind == "TRI" else
           [f"{NI_BASE}/BackPage/getHistoricaldatatabletoString", f"{NI_BASE}/Backpage.aspx/getHistoricaldatatabletoString"])
    s, rows, cur = _ni_session(), [], start
    while cur <= end:
        nxt = min(cur + timedelta(days=360), end)
        rows += _ni_rows(s, eps, api_name, cur, nxt)
        cur = nxt + timedelta(days=1)
        time.sleep(0.3)
    return _rows_to_series(rows, kind)


def fetch_index_yahoo(ticker: str, start: date, end: date) -> pd.Series:
    import yfinance as yf
    df = yf.download(ticker, start=start, end=end + timedelta(days=1), auto_adjust=False, progress=False)
    if df is None or df.empty:
        raise ValueError(f"Yahoo returned nothing for {ticker}")
    c = df["Close"]
    c = c.iloc[:, 0] if isinstance(c, pd.DataFrame) else c
    c.index = pd.to_datetime(c.index).tz_localize(None)
    return c.dropna()


def monthly_last(ser: pd.Series) -> pd.Series:
    return ser.groupby(ser.index.to_period("M")).last()


def rs_index_monthly(start: date, end: date, ticker: str = "^NSEI") -> pd.Series:
    """Month-end closes of the RS index (Nifty 50, or the S&P 500 for US universes): the denominator
    of relative strength."""
    return monthly_last(fetch_index_yahoo(ticker, start, end))


def benchmark_monthly(start: date, end: date, market: str = "IN") -> tuple[pd.Series, str]:
    """Nifty 50 TRI month-end values, with the price index as fallback. US: the S&P 500 TRI, with the
    S&P 500 price index as fallback."""
    if market == "US":
        try:
            return monthly_last(fetch_index_yahoo(US_BENCH_TRI, start, end)), \
                "S&P 500 Total Return Index (Yahoo)"
        except Exception:  # noqa: BLE001
            return monthly_last(fetch_index_yahoo(US_BENCH_PRICE, start, end)), \
                "S&P 500 price index (Yahoo); TRI unavailable, so dividends are not included"
    errs = []
    for kind, label in (("TRI", "Nifty 50 Total Return Index (niftyindices.com)"),
                        ("PRICE", "Nifty 50 price index (niftyindices.com); TRI unavailable")):
        try:
            return monthly_last(fetch_index_niftyindices("NIFTY 50", start, end, kind)), label
        except Exception as e:  # noqa: BLE001
            errs.append(f"{label}: {e}")
    return monthly_last(fetch_index_yahoo("^NSEI", start, end)), \
        "Nifty 50 price index (Yahoo); TRI unavailable, so dividends are not included"
