"""Daily cross-posting on hub: one video per platform per day until the plan is empty (owner, 1.01.2027: «постінг
повинен бути щоденно, поки відео для цього не скінчаться»). Started by launchd, com.claude.au-xpost.{youtube,linkedin}.

  promo/.venv/bin/python promo/publish/xpost_daily.py youtube|linkedin [--dry]

Everything (checks, ledger, one-per-day, target lock, STOP file) is xpost.py. This file only adds:
  ~/.au-xpost/HOLD   reel ids, one per line, that must not go out yet (owner has not approved the file)
  a non-zero exit and a line with ERROR in the log when a post did not end as done
Stop everything: touch ~/.au-xpost/STOP
"""
import sys

import xpost as X


def main():
    only, live = sys.argv[1], "--dry" not in sys.argv
    if only not in X.PLATFORMS:
        raise SystemExit(__doc__)
    hold_file = X.HOME / "HOLD"
    hold = {l.split("#")[0].strip() for l in hold_file.read_text().splitlines()} if hold_file.exists() else set()
    every = X.plan
    X.plan = lambda: [e for e in every() if e["reel"] not in hold]
    real = X.jd

    def jd(cfg):
        call = real(cfg)

        def f(method, path, reel, step, **kw):
            out = call(method, path, reel, step, **kw)
            # POST /assets answers {"deduplicated":…, "asset": {"id":…}}; keep both shapes readable
            return {**out, "id": out["asset"]["id"]} if path == "/assets" and isinstance(out.get("asset"), dict) else out
        return f
    X.jd = jd
    before = {r["reel"] for r in X.ledger() if r["platform"] == only and r["step"] == "done"}
    print(f"--- {X.dt.datetime.now(X.TZ):%d.%m %H:%M} {only} live={live} hold={sorted(h for h in hold if h)}", flush=True)
    X.cmd_run(live, only)
    started = {r["reel"] for r in X.ledger() if r["platform"] == only}
    done = {r["reel"] for r in X.ledger() if r["platform"] == only and r["step"] == "done"}
    print("posted:", sorted(done - before) or "nothing new")
    later = X.waiting_for_run_at(only)          # scheduled with --run-at for a time still ahead: expected
    if later:
        print("scheduled for later:", sorted(later))
    if live and started - done - later:
        raise SystemExit(f"ERROR: started but not done: {sorted(started - done - later)}")


if __name__ == "__main__":
    try:
        main()
    except Exception as err:  # one readable line for the log watcher, then the trace
        print(f"ERROR: {type(err).__name__}: {str(err)[:300]}", flush=True)
        raise
