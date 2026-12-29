"""更新所有資料模組，寫到 data/<模組>.json 和 data/all.json。

新增一種資訊：在 scripts/modules/ 加一個有 fetch(config) 的檔案，
再把名稱加進 config.json 的 "modules"。
"""
import importlib
import json
import os
import sys
import traceback
from datetime import datetime, timezone, timedelta

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
DATA = os.path.join(ROOT, "data")
TW = timezone(timedelta(hours=8))
VOLATILE = {"fetched_at", "failed_at"}


def strip(d):
    if isinstance(d, dict):
        return {k: strip(v) for k, v in d.items() if k not in VOLATILE}
    if isinstance(d, list):
        return [strip(v) for v in d]
    return d


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def save_if_changed(path, obj):
    old = load(path)
    if old is not None and strip(old) == strip(obj):
        return False
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)
        f.write("\n")
    return True


def main():
    with open(os.path.join(ROOT, "config.json"), encoding="utf-8") as f:
        config = json.load(f)
    os.makedirs(DATA, exist_ok=True)
    now = datetime.now(TW).isoformat(timespec="seconds")
    combined = {"location": config["location"]["name"], "fetched_at": now}
    failures = 0

    for name in config.get("modules", []):
        path = os.path.join(DATA, f"{name}.json")
        try:
            mod = importlib.import_module(f"modules.{name}")
            result = mod.fetch(config)
            result["ok"] = True
            result["fetched_at"] = now
            changed = save_if_changed(path, result)
            print(f"[{name}] ok{' (changed)' if changed else ''}")
        except Exception as e:
            failures += 1
            traceback.print_exc()
            # 保留上一次成功的資料，只標記這次失敗
            result = load(path) or {}
            result["ok"] = False
            result["error"] = f"{type(e).__name__}: {e}"[:300]
            result["failed_at"] = now
            save_if_changed(path, result)
            print(f"[{name}] FAILED: {result['error']}")
        combined[name] = result

    save_if_changed(os.path.join(DATA, "all.json"), combined)
    if failures == len(config.get("modules", [])):
        sys.exit(1)


if __name__ == "__main__":
    main()
