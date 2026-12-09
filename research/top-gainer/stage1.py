"""Tahap 1: 1H semua simbol, 110 hari. Simpan per simbol."""
import time, json, os, sys
from concurrent.futures import ThreadPoolExecutor
from bitget import symbols, cached, DATA
H = 3_600_000
END = (int(time.time() * 1000) // 86_400_000) * 86_400_000  # 00:00 UTC hari ini
START = END - 110 * 86_400_000
syms = symbols(); json.dump({"end": END, "start": START, "symbols": syms}, open(os.path.join(DATA, "meta.json"), "w"))
print("simbol", len(syms), flush=True)
done = [0]
def job(s):
    try: cached(s["symbol"], "1H", START, END)
    except Exception as e: print("ERR", s["symbol"], str(e)[:80], flush=True)
    done[0] += 1
    if done[0] % 50 == 0: print("progress", done[0], flush=True)
with ThreadPoolExecutor(16) as ex: list(ex.map(job, syms))
print("SELESAI", flush=True)
