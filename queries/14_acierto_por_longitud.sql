-- Subpregunta 4. ¿Cambia el acierto con la longitud del texto, medida en tokens del modelo?
-- Tramos fijos de tokens (no caracteres: un carácter japonés no equivale a uno alemán).
-- media_estrellas_reales: avisa si un tramo tiene más reseñas negativas o positivas que otro.
WITH j AS (
    SELECT r.language, r.stars, p.pred_stars,
           CASE WHEN p.n_tokens <= 16  THEN '01: <=16'
                WHEN p.n_tokens <= 32  THEN '02: 17-32'
                WHEN p.n_tokens <= 64  THEN '03: 33-64'
                WHEN p.n_tokens <= 128 THEN '04: 65-128'
                WHEN p.n_tokens <= 512 THEN '05: 129-512'
                ELSE '06: >512 (truncada)' END AS tramo_tokens
    FROM reviews r JOIN predictions p USING (row_id)
)
SELECT language AS idioma, tramo_tokens,
       count(*) AS resenas,
       round(100 * avg((pred_stars = stars)::INT), 2)           AS pct_exacto,
       round(100 * avg((abs(pred_stars - stars) <= 1)::INT), 2) AS pct_a_1_estrella,
       round(avg(stars), 3)                                     AS media_estrellas_reales
FROM j
GROUP BY language, tramo_tokens
ORDER BY idioma, tramo_tokens;
