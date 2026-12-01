-- Verificación. Cuadra las cifras de otras consultas por un camino distinto:
--  * total_matriz (suma de la matriz de confusión, consulta 12) = resenas_tabla (consulta 00);
--  * pct_exacto_desde_matriz (diagonal / total) = pct_exacto de la consulta 11;
--  * cuadra = true en todas las filas.
WITH matriz AS (
    SELECT r.language, r.stars, p.pred_stars, count(*) AS n
    FROM reviews r JOIN predictions p USING (row_id)
    GROUP BY r.language, r.stars, p.pred_stars
),
desde_matriz AS (
    SELECT coalesce(language, 'TOTAL') AS idioma,
           sum(n)::BIGINT AS total_matriz,
           sum(n) FILTER (stars = pred_stars)::BIGINT AS diagonal
    FROM matriz
    GROUP BY ROLLUP (language)
),
desde_tabla AS (
    SELECT coalesce(language, 'TOTAL') AS idioma, count(*) AS resenas_tabla
    FROM reviews
    GROUP BY ROLLUP (language)
)
SELECT idioma, total_matriz, resenas_tabla, diagonal,
       round(100.0 * diagonal / total_matriz, 2) AS pct_exacto_desde_matriz,
       total_matriz = resenas_tabla              AS cuadra
FROM desde_matriz JOIN desde_tabla USING (idioma)
ORDER BY (idioma = 'TOTAL'), idioma;
