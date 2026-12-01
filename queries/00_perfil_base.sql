-- Subpregunta 1. ¿Cuántas reseñas hay por idioma y qué calidad tiene cada columna?
-- Una fila por idioma + una fila TOTAL. Unidad: reseñas (row_id).
SELECT
    coalesce(language, 'TOTAL')                                   AS idioma,
    count(*)                                                      AS resenas,
    count(DISTINCT review_id)                                     AS review_id_distintos,
    count(DISTINCT product_id)                                    AS productos,
    count(DISTINCT reviewer_id)                                   AS autores,
    count(*) - count(review_body)                                 AS body_nulos,
    count(*) FILTER (trim(review_body) = '')                      AS body_vacios,
    count(*) - count(review_title)                                AS title_nulos,
    count(*) - count(product_category)                            AS categoria_nulos,
    min(length(review_body))                                      AS caracteres_min,
    round(median(length(review_body)), 0)                         AS caracteres_mediana,
    max(length(review_body))                                      AS caracteres_max,
    round(avg(stars), 3)                                          AS media_estrellas
FROM reviews
GROUP BY ROLLUP (language)
ORDER BY (language IS NULL), language;
