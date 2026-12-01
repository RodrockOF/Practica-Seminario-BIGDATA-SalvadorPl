-- Subpreguntas 1 y 2. ¿Cuánto pesan los textos repetidos con estrellas distintas en el error?
-- Acierto en reseñas con texto único, repetido con las mismas estrellas y repetido con estrellas distintas.
WITH grupos AS (
    SELECT language, review_body, count(*) AS copias, count(DISTINCT stars) AS estrellas_distintas
    FROM reviews
    GROUP BY language, review_body
),
j AS (
    SELECT r.language, r.stars, p.pred_stars,
           CASE WHEN g.copias = 1 THEN '1: texto unico'
                WHEN g.estrellas_distintas = 1 THEN '2: repetido - mismas estrellas'
                ELSE '3: repetido - estrellas distintas' END AS tipo_texto
    FROM reviews r
    JOIN predictions p USING (row_id)
    JOIN grupos g ON g.language = r.language AND g.review_body = r.review_body
)
SELECT language AS idioma, tipo_texto, count(*) AS resenas,
       round(100 * avg((pred_stars = stars)::INT), 2) AS pct_exacto
FROM j
GROUP BY language, tipo_texto
ORDER BY idioma, tipo_texto;
