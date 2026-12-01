-- Subpregunta 1. ¿Está equilibrado el dataset por idioma y estrella?
-- Si todas las celdas valen lo mismo, la media de estrellas por idioma es un artefacto del diseño.
SELECT language AS idioma,
       stars    AS estrellas,
       count(*) AS resenas,
       round(100.0 * count(*) / sum(count(*)) OVER (PARTITION BY language), 2) AS pct_del_idioma
FROM reviews
GROUP BY language, stars
ORDER BY idioma, estrellas;
