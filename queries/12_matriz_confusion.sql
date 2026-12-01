-- Subpregunta 3. ¿Hacia dónde se equivoca? Matriz de confusión por idioma.
-- pct_de_la_fila: de las reseñas con esas estrellas reales, % que el modelo puso en estrellas_predichas.
SELECT r.language   AS idioma,
       r.stars      AS estrellas_reales,
       p.pred_stars AS estrellas_predichas,
       count(*)     AS resenas,
       round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY r.language, r.stars), 2) AS pct_de_la_fila
FROM reviews r JOIN predictions p USING (row_id)
GROUP BY r.language, r.stars, p.pred_stars
ORDER BY idioma, estrellas_reales, estrellas_predichas;
