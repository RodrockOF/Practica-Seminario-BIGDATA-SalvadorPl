-- Verificación manual. Muestra repetible de errores graves (|predicha - real| >= 3) para revisarlos a mano:
-- 3 por idioma, elegidos con un hash fijo de row_id (no al azar sin semilla).
-- Sirve para comprobar si el modelo se equivoca o si la estrella real contradice el texto.
WITH graves AS (
    SELECT r.row_id, r.language, r.stars, p.pred_stars, p.confidence,
           left(replace(r.review_body, chr(10), ' '), 160) AS texto,
           row_number() OVER (PARTITION BY r.language ORDER BY hash(r.row_id), r.row_id) AS orden
    FROM reviews r JOIN predictions p USING (row_id)
    WHERE abs(p.pred_stars - r.stars) >= 3
)
SELECT language AS idioma, row_id, stars AS estrellas_reales, pred_stars AS estrellas_predichas,
       round(confidence, 3) AS confianza, texto
FROM graves
WHERE orden <= 3
ORDER BY idioma, row_id;
