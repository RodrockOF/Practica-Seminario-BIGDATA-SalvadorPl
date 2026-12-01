-- Subpregunta 2. ¿Cuánto acierta el modelo en cada idioma?
-- Exactitud, ±1 estrella, error medio absoluto (MAE) y sesgo (media de predicha - real).
-- ic95_exacto: semiamplitud del intervalo de confianza al 95 % de la exactitud, en puntos porcentuales.
-- Línea base: acertar al azar con 5 clases equilibradas = 20 % exacto.
WITH j AS (
    SELECT r.language, r.stars, p.pred_stars
    FROM reviews r JOIN predictions p USING (row_id)
),
m AS (
    SELECT coalesce(language, 'TOTAL') AS idioma,
           CASE WHEN language IN ('de', 'en', 'es', 'fr') THEN 'si'
                WHEN language IN ('ja', 'zh') THEN 'no' END AS idioma_en_entrenamiento,
           count(*)                                 AS resenas,
           avg((pred_stars = stars)::INT)           AS exacto,
           avg((abs(pred_stars - stars) <= 1)::INT) AS a_1,
           avg(abs(pred_stars - stars))             AS mae,
           avg(pred_stars - stars)                  AS sesgo
    FROM j
    GROUP BY ROLLUP (language)
)
SELECT idioma, idioma_en_entrenamiento, resenas,
       round(100 * exacto, 2)                                       AS pct_exacto,
       round(100 * 1.96 * sqrt(exacto * (1 - exacto) / resenas), 2) AS ic95_exacto,
       round(100 * a_1, 2)                                          AS pct_a_1_estrella,
       round(mae, 3)                                                AS mae,
       round(sesgo, 3)                                              AS sesgo
FROM m
ORDER BY (idioma = 'TOTAL'), idioma;
