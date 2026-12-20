import os
import time
import logging

import MetaTrader5 as mt5

from bot.config import load_config
from bot import mt5_client as mc, scanner, execution
from bot import signal as sig
from bot.risk import RiskManager
from bot.review import Review


def setup_logging():
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
        handlers=[logging.FileHandler("logs/bot.log", encoding="utf-8"), logging.StreamHandler()],
    )


def main():
    setup_logging()
    log = logging.getLogger("main")
    cfg = load_config()
    magic = cfg["magic"]

    acc = mc.connect(cfg["account"]["require_demo"])
    log.info("Connected: login=%s server=%s balance=%.2f %s", acc.login, acc.server, acc.balance, acc.currency)

    names = [mc.resolve_symbol(b, cfg["symbols"]["suffix"]) for b in cfg["symbols"]["candidates"]]
    symbols = [n for n in names if n]
    if not symbols:
        raise RuntimeError("কোনো symbol পাওয়া যায়নি। config.yaml-এর candidates/suffix ঠিক করো।")
    log.info("Symbols: %s", symbols)

    risk = RiskManager(cfg, magic)
    review = Review(magic)
    watch = mc.TickWatch()
    last_bar = {}
    ranked = []
    last_scan = 0.0
    last_report = time.time()
    h_start, h_end = cfg["trading_hours_server"]

    try:
        while True:
            try:
                now = time.time()
                execution.close_old_positions(cfg, magic)

                if now - last_scan >= cfg["scanner"]["interval_sec"]:
                    live = [s for s in symbols if watch.alive(s)]
                    ranked = scanner.rank(live, cfg)
                    last_scan = now
                    log.info("Ranking: %s", [(r["symbol"], round(r["score"], 1)) for r in ranked])

                for item in ranked[: cfg["scanner"]["top_n"]]:
                    s = item["symbol"]
                    hour = mc.server_hour(s)
                    if hour is None or not (h_start <= hour < h_end):
                        continue
                    if not watch.alive(s):
                        continue
                    ok, why = risk.can_trade(s)
                    if not ok:
                        continue
                    m1 = mc.get_rates(s, "M1")
                    if m1 is None:
                        continue
                    bar_time = m1["time"].iloc[-1]
                    if last_bar.get(s) == bar_time:
                        continue  # প্রতি বারে একবারই দেখবে
                    last_bar[s] = bar_time

                    side = sig.entry(m1, item["trend"], cfg["strategy"])
                    if side == 0:
                        continue
                    plan = risk.plan(s, item["atr1"])
                    if plan is None:
                        continue
                    res = execution.open_trade(s, side, plan, cfg, magic)
                    if res:
                        risk.record(s)
                        review.log_trade({
                            "symbol": s, "side": "BUY" if side == 1 else "SELL",
                            "lots": plan["lots"], "price": res["price"], "sl": res["sl"],
                            "tp": res["tp"], "ticket": res["ticket"],
                            "atr1": round(item["atr1"], 5), "score": round(item["score"], 2),
                        })

                if now - last_report > 3600:
                    tick = mt5.symbol_info_tick(symbols[0])
                    if tick:
                        review.report(tick.time)
                    last_report = now

                time.sleep(cfg["loop_sleep_sec"])
            except KeyboardInterrupt:
                raise
            except Exception:
                log.exception("Loop error")
                time.sleep(5)
                if mt5.terminal_info() is None:
                    try:
                        mc.connect(cfg["account"]["require_demo"])
                    except Exception:
                        log.exception("Reconnect failed")
    except KeyboardInterrupt:
        log.info("Stopping...")
    finally:
        tick = mt5.symbol_info_tick(symbols[0]) if symbols else None
        if tick:
            review.report(tick.time)
        mt5.shutdown()


if __name__ == "__main__":
    main()
