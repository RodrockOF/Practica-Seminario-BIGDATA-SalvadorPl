-- Subpregunta 5 (contexto). ¿Pesa igual cada categoría en cada idioma?
-- Si no, una comparación global por categoría mezcla el efecto del idioma.
SELECT product_category AS categoria,
       language         AS idioma,
       count(*)         AS resenas,
       round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY language), 2) AS pct_del_idioma
FROM reviews
GROUP BY product_category, language
ORDER BY categoria, idioma;
