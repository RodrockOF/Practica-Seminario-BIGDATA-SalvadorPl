-- Subpregunta 1. ¿Cuántas reseñas repiten exactamente el mismo texto que otra del mismo idioma,
-- y en cuántas de esas el mismo texto aparece con estrellas distintas (imposible de acertar leyendo solo el texto)?
WITH grupos AS (
    SELECT language, review_body,
           count(*)              AS copias,
           count(DISTINCT stars) AS estrellas_distintas
    FROM reviews
    GROUP BY language, review_body
)
SELECT coalesce(language, 'TOTAL')                                       AS idioma,
       sum(copias)::BIGINT                                               AS resenas,
       coalesce(sum(copias) FILTER (copias > 1), 0)::BIGINT              AS resenas_texto_repetido,
       count(*) FILTER (copias > 1)                                      AS textos_repetidos,
       coalesce(sum(copias) FILTER (estrellas_distintas > 1), 0)::BIGINT AS resenas_texto_con_estrellas_distintas,
       round(100.0 * sum(copias) FILTER (copias > 1) / sum(copias), 2)   AS pct_texto_repetido,
       max(copias)                                                       AS max_copias_mismo_texto
FROM grupos
GROUP BY ROLLUP (language)
ORDER BY (language IS NULL), language;
