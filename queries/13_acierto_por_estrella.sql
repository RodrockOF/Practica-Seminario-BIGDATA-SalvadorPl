-- Subpregunta 3. ¿Acierta igual en todas las estrellas reales? Por idioma y estrella.
SELECT r.language AS idioma,
       r.stars    AS estrellas_reales,
       count(*)   AS resenas,
       round(100 * avg((p.pred_stars = r.stars)::INT), 2)           AS pct_exacto,
       round(100 * avg((abs(p.pred_stars - r.stars) <= 1)::INT), 2) AS pct_a_1_estrella,
       round(avg(p.pred_stars - r.stars), 3)                        AS sesgo
FROM reviews r JOIN predictions p USING (row_id)
GROUP BY r.language, r.stars
ORDER BY idioma, estrellas_reales;
