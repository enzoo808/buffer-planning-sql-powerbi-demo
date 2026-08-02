-- ============================================================
-- queries.sql
-- Buffer Planning & Duruş Analitiği Projesi - Analitik SQL Sorguları
-- Bu sorguları DB Browser for SQLite'ta "Execute SQL" sekmesinde
-- calistirabilirsin (buffer_planning.db acikken).
-- ============================================================

-- 1) Aylik ortalama buffer gap trendi (hat bazli degil, genel)
-- Amac: Zaman icinde buffer/safety-stock sapmasinin nasil azaldigini gormek
SELECT
    strftime('%Y-%m', record_date) AS ay,
    period,
    ROUND(AVG(buffer_gap), 2) AS ortalama_buffer_gap
FROM buffer_levels
GROUP BY ay, period
ORDER BY ay;


-- 2) Manuel vs Optimize donem karsilastirmasi: ortalama buffer gap
-- Amac: %64.2'lik iyilesmenin veri setinde nasil goruldugunu ozetlemek
SELECT
    period,
    ROUND(AVG(buffer_gap), 2) AS ortalama_buffer_gap,
    COUNT(*) AS kayit_sayisi
FROM buffer_levels
GROUP BY period;


-- 3) Hat bazinda toplam durus suresi ve olay sayisi
-- Amac: Hangi hat en cok durus yasiyor, JOIN kullanimi
SELECT
    pl.line_name,
    se.period,
    COUNT(*) AS durus_olay_sayisi,
    ROUND(SUM(se.duration_minutes), 1) AS toplam_durus_dakika,
    ROUND(AVG(se.duration_minutes), 1) AS ortalama_durus_dakika
FROM stoppage_events se
JOIN production_lines pl ON se.line_id = pl.line_id
GROUP BY pl.line_name, se.period
ORDER BY pl.line_name, se.period;


-- 4) Asama (stage) bazinda en cok durusa neden olan noktalar
-- Amac: Hangi asamanin (Dizgi/Manuel Montaj/Test) en cok soruna yol actigini bulmak
SELECT
    stage,
    COUNT(*) AS olay_sayisi,
    ROUND(SUM(duration_minutes), 1) AS toplam_dakika
FROM stoppage_events
WHERE period = 'manual'
GROUP BY stage
ORDER BY toplam_dakika DESC;


-- 5) Planlama suresi karsilastirmasi: manuel vs optimize model
-- Amac: %96'lik planlama suresi azalmasini gostermek
SELECT
    method,
    COUNT(*) AS oturum_sayisi,
    ROUND(AVG(planning_duration_minutes), 1) AS ortalama_sure_dk,
    ROUND(MIN(planning_duration_minutes), 1) AS min_sure_dk,
    ROUND(MAX(planning_duration_minutes), 1) AS max_sure_dk
FROM planning_sessions
GROUP BY method;


-- 6) Yuzde iyilesme hesaplama (window function / subquery ornegi)
-- Amac: Manuel donem ortalamasina gore optimize donemde ne kadar iyilesme oldugunu
--       tek sorguda hesaplamak (SQL'de daha ileri seviye kullanim)
WITH ozet AS (
    SELECT
        period,
        AVG(buffer_gap) AS ort_gap
    FROM buffer_levels
    GROUP BY period
)
SELECT
    (SELECT ort_gap FROM ozet WHERE period = 'manual')     AS manuel_ort_gap,
    (SELECT ort_gap FROM ozet WHERE period = 'optimized')  AS optimize_ort_gap,
    ROUND(
        100.0 * (
            (SELECT ort_gap FROM ozet WHERE period = 'manual') -
            (SELECT ort_gap FROM ozet WHERE period = 'optimized')
        ) / (SELECT ort_gap FROM ozet WHERE period = 'manual'),
        1
    ) AS iyilesme_yuzdesi;


-- 7) Haftalik durus trendi (hat ve tarih bazinda pivot benzeri gorunum)
-- Amac: Power BI'a aktarilacak zaman serisi verisi hazirlamak
SELECT
    strftime('%Y-%m', event_date) AS ay,
    pl.line_name,
    COUNT(*) AS durus_sayisi
FROM stoppage_events se
JOIN production_lines pl ON se.line_id = pl.line_id
GROUP BY ay, pl.line_name
ORDER BY ay, pl.line_name;
