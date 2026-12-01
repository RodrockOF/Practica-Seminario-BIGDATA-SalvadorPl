-- Comprobación previa. ¿Tiene cada reseña exactamente una predicción? ¿Cuántas se truncaron a 512 tokens?
-- Si resenas != predicciones_unidas, ninguna métrica posterior es válida.
SELECT coalesce(r.language, 'TOTAL')                              AS idioma,
       count(*)                                                   AS resenas,
       count(p.row_id)                                            AS predicciones_unidas,
       count(*) - count(p.row_id)                                 AS sin_prediccion,
       count(*) FILTER (p.truncated)                              AS truncadas_512_tokens,
       round(100.0 * count(*) FILTER (p.truncated) / count(*), 3) AS pct_truncadas,
       round(median(p.n_tokens), 0)                               AS tokens_mediana,
       quantile_disc(p.n_tokens, 0.9)                             AS tokens_p90,
       max(p.n_tokens)                                            AS tokens_max
FROM reviews r
LEFT JOIN predictions p USING (row_id)
GROUP BY ROLLUP (r.language)
ORDER BY (r.language IS NULL), r.language;
