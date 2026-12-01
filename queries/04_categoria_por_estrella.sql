-- Subpregunta 1. Dentro de cada idioma las estrellas están equilibradas, pero ¿también dentro de cada categoría?
-- % de reseñas de 1 y de 5 estrellas por categoría e idioma (solo grupos con n >= 1000).
SELECT language AS idioma,
       product_category AS categoria,
       count(*) AS resenas,
       round(100.0 * count(*) FILTER (stars = 1) / count(*), 2) AS pct_1_estrella,
       round(100.0 * count(*) FILTER (stars = 5) / count(*), 2) AS pct_5_estrellas
FROM reviews
GROUP BY language, product_category
HAVING count(*) >= 1000
ORDER BY idioma, pct_1_estrella DESC, categoria;
