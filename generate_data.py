"""
generate_data.py

Bu script, portfolyo/SQL-PowerBI projesi icin SENTETIK (uydurma) bir
uretim planlama veri seti olusturur ve buffer_planning.db adinda bir
SQLite veritabanina yazar.

ONEMLI: Bu veriler GERCEK BEKO VERISI DEGILDIR. Gizlilik nedeniyle
gercek sirket verisi kullanilamaz. Bu script, bitirme projesindeki
senaryoyu (coklu-donem uretim planlama, buffer/safety-stock, duruslar,
planlama suresi) taklit eden GERCEKCI ama TAMAMEN UYDURMA bir veri
seti uretir. Portfolyo projesi olarak kullanmak icin uygundur.

Calistirmak icin:
    pip install pandas numpy
    python generate_data.py

Cikti: buffer_planning.db (SQLite veritabani, 4 tablo icerir)
"""

import sqlite3
import numpy as np
import pandas as pd
from datetime import date, timedelta

np.random.seed(42)  # ayni veriyi her calistirmada uretmek icin sabit tohum

DB_PATH = "buffer_planning.db"

# ---------------------------------------------------------------
# 1) production_lines
# ---------------------------------------------------------------
lines = pd.DataFrame({
    "line_id": [1, 2, 3, 4],
    "line_name": ["OTD Hatti", "MD Hatti", "TA Hatti", "Son Montaj Hatti"],
    "plant": ["Cerkezkoy"] * 4,
})

# ---------------------------------------------------------------
# 2) Tarih araligi: 6 ay "manuel planlama" donemi + 6 ay
#    "optimizasyon modeli devrede" donemi
# ---------------------------------------------------------------
start_date = date(2025, 8, 1)
end_date = date(2026, 7, 31)
all_dates = pd.date_range(start_date, end_date, freq="D")

CUTOVER_DATE = date(2026, 2, 1)  # bu tarihten sonra optimizasyon modeli devrede

# ---------------------------------------------------------------
# 3) buffer_levels: her hat, her gun icin hedef ve gerceklesen buffer
# ---------------------------------------------------------------
buffer_rows = []
record_id = 1
for d in all_dates:
    is_optimized = d.date() >= CUTOVER_DATE
    for _, line in lines.iterrows():
        target = np.random.uniform(80, 120)
        if is_optimized:
            # optimizasyon sonrasi: gap kucuk (yaklasik %64.2 azalma senaryosuna uygun)
            gap_pct = np.random.uniform(0.02, 0.09)
        else:
            # manuel donem: gap buyuk
            gap_pct = np.random.uniform(0.15, 0.32)
        actual = target * (1 - gap_pct) if np.random.rand() > 0.5 else target * (1 + gap_pct)
        gap = round(abs(target - actual), 2)
        buffer_rows.append({
            "record_id": record_id,
            "line_id": line["line_id"],
            "record_date": d.date().isoformat(),
            "buffer_target": round(target, 2),
            "buffer_actual": round(actual, 2),
            "buffer_gap": gap,
            "period": "optimized" if is_optimized else "manual",
        })
        record_id += 1

buffer_levels = pd.DataFrame(buffer_rows)

# ---------------------------------------------------------------
# 4) stoppage_events: rastgele durus olaylari (optimizasyon sonrasi
#    cok daha az ve daha kisa - ~%92.1 azalma senaryosuna uygun)
# ---------------------------------------------------------------
stages = ["Dizgi", "Manuel Montaj", "Test"]
stoppage_rows = []
event_id = 1
for d in all_dates:
    is_optimized = d.date() >= CUTOVER_DATE
    for _, line in lines.iterrows():
        # manuel donemde gunde ortalama ~0.35 olay/hat, optimizasyon sonrasi ~0.03
        lam = 0.03 if is_optimized else 0.35
        n_events = np.random.poisson(lam)
        for _ in range(n_events):
            duration = np.random.uniform(5, 25) if is_optimized else np.random.uniform(20, 90)
            stoppage_rows.append({
                "event_id": event_id,
                "line_id": line["line_id"],
                "event_date": d.date().isoformat(),
                "stage": np.random.choice(stages),
                "duration_minutes": round(duration, 1),
                "period": "optimized" if is_optimized else "manual",
            })
            event_id += 1

stoppage_events = pd.DataFrame(stoppage_rows)

# ---------------------------------------------------------------
# 5) planning_sessions: haftalik planlama oturumlari, sure (dakika)
#    manuel: 360-480 dk (6-8 saat) | optimize: ~15-25 dk (~19 dk ort. -> %96 azalma)
# ---------------------------------------------------------------
weekly_dates = pd.date_range(start_date, end_date, freq="W-MON")
planning_rows = []
session_id = 1
for d in weekly_dates:
    is_optimized = d.date() >= CUTOVER_DATE
    duration = np.random.uniform(15, 25) if is_optimized else np.random.uniform(360, 480)
    planning_rows.append({
        "session_id": session_id,
        "session_date": d.date().isoformat(),
        "method": "optimized_model" if is_optimized else "manual",
        "planning_duration_minutes": round(duration, 1),
    })
    session_id += 1

planning_sessions = pd.DataFrame(planning_rows)

# ---------------------------------------------------------------
# SQLite'a yaz
# ---------------------------------------------------------------
conn = sqlite3.connect(DB_PATH)
lines.to_sql("production_lines", conn, if_exists="replace", index=False)
buffer_levels.to_sql("buffer_levels", conn, if_exists="replace", index=False)
stoppage_events.to_sql("stoppage_events", conn, if_exists="replace", index=False)
planning_sessions.to_sql("planning_sessions", conn, if_exists="replace", index=False)
conn.commit()
conn.close()

print(f"Tamamlandi: {DB_PATH}")
print(f"  production_lines   : {len(lines)} satir")
print(f"  buffer_levels      : {len(buffer_levels)} satir")
print(f"  stoppage_events    : {len(stoppage_events)} satir")
print(f"  planning_sessions  : {len(planning_sessions)} satir")
