-- Subpregunta 5. ¿En qué categorías falla el modelo más que la media de SU idioma?
-- Solo grupos con n >= 1000. diferencia_pp = exactitud de la categoría - exactitud del idioma.
-- significativa = la diferencia supera 2 errores estándar de la categoría (aprox. 95 %).
WITH j AS (
    SELECT r.language, r.product_category, (p.pred_stars = r.stars)::INT AS acierto
    FROM reviews r JOIN predictions p USING (row_id)
),
idioma AS (
    SELECT language, avg(acierto) AS exacto_idioma FROM j GROUP BY language
),
cat AS (
    SELECT language, product_category, count(*) AS resenas, avg(acierto) AS exacto
    FROM j GROUP BY language, product_category
    HAVING count(*) >= 1000
)
SELECT c.language AS idioma, c.product_category AS categoria, c.resenas,
       round(100 * c.exacto, 2)                     AS pct_exacto,
       round(100 * i.exacto_idioma, 2)              AS pct_exacto_idioma,
       round(100 * (c.exacto - i.exacto_idioma), 2) AS diferencia_pp,
       abs(c.exacto - i.exacto_idioma) > 2 * sqrt(c.exacto * (1 - c.exacto) / c.resenas) AS significativa
FROM cat c JOIN idioma i USING (language)
ORDER BY idioma, diferencia_pp, categoria;
