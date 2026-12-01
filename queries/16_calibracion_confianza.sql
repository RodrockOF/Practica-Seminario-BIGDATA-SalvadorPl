-- Subpregunta 6. Cuando el modelo está más seguro, ¿acierta más? Tramos de 0,1 de confianza.
-- Un modelo bien calibrado tiene pct_exacto parecido a confianza_media_pct.
WITH j AS (
    SELECT r.language, r.stars, p.pred_stars, p.confidence,
           least(floor(p.confidence * 10)::INT, 9) AS tramo
    FROM reviews r JOIN predictions p USING (row_id)
)
SELECT language AS idioma,
       printf('%.1f-%.1f', tramo / 10, (tramo + 1) / 10) AS tramo_confianza,
       count(*) AS resenas,
       round(100 * avg(confidence), 2)                AS confianza_media_pct,
       round(100 * avg((pred_stars = stars)::INT), 2) AS pct_exacto
FROM j
GROUP BY language, tramo
ORDER BY idioma, tramo_confianza;
