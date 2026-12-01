---
name: evaluar-clasificador-texto
description: Método para convertir texto libre en una columna con un modelo de Hugging Face y medir bien su error (exactitud, ±1, MAE, matriz de confusión, desglose por grupos y calibración de la confianza). Úsala cuando haya que clasificar reseñas, comparar predicción con etiqueta real o decir «el modelo acierta X %».
---

# Evaluar un clasificador de texto sobre datos grandes

## Reparto del trabajo
- **Claude no clasifica textos leyéndolos**: no escala, gasta cuota y no se puede repetir.
- El modelo de Hugging Face clasifica en el ordenador del usuario con `scripts/classify_reviews.py`
  (GPU si la hay). El resultado es la tabla `predictions` (una fila por `row_id`).
- DuckDB mide el error con SQL (`queries/`). A Python solo vuelven los resultados agregados.

## Antes de clasificar
1. Prueba el script con `--limit 2000` y mira la velocidad y el acierto. No lances el millón a ciegas.
   La prueba tiene que ser una **muestra aleatoria con semilla**, nunca las primeras filas: si el fichero
   está ordenado, como este, el acierto de la prueba no representa nada.
2. Fija la **versión** (commit) del modelo y del dataset en `scripts/common.py`.
3. Si usas fp16 en GPU, mide cuánto cambia frente a fp32: `--check-precision 20000`.
   Si cambia más de un 0,5 % de las predicciones, usa `--fp32`.
4. Recalcula las métricas principales por un camino distinto al SQL: `uv run scripts/verify_metrics.py`
   (pyarrow + numpy) tiene que decir «COINCIDE CON EL SQL».
5. Comprueba la cobertura: `count(*)` de `predictions` debe ser igual a `count(*)` de `reviews`.
   Haz el `JOIN` por `row_id` y verifica que no se pierde ni se duplica ninguna fila.

## Métricas (todas con su n)
| Métrica | SQL | Para qué |
|---|---|---|
| Exactitud | `avg((pred_stars = stars)::INT)` | % de aciertos exactos |
| ±1 estrella | `avg((abs(pred_stars - stars) <= 1)::INT)` | errores graves frente a matices |
| MAE | `avg(abs(pred_stars - stars))` | magnitud media del error |
| Sesgo | `avg(pred_stars - stars)` | ¿tiende a puntuar alto o bajo? |
| Matriz de confusión | `GROUP BY stars, pred_stars` | hacia dónde se equivoca |

- Calcula los porcentajes en SQL y redondea allí (`round(100.0 * ..., 2)`).
- **Línea base obligatoria:** con 5 clases equilibradas, acertar al azar da un 20 % exacto.
  Una exactitud solo es «buena» comparada con esa base y con lo que declara la ficha del modelo.
- La **exactitud global media** esconde diferencias: desglosa siempre por idioma y por estrella real.

## Desgloses por grupo
- Compara un grupo con **su propio idioma**, no con la media global: los idiomas tienen niveles de acierto muy distintos.
- Exige `n >= 1000` reseñas por grupo para destacar una diferencia, y muestra el intervalo de confianza
  al 95 % de una proporción: `1.96 * sqrt(p * (1 - p) / n)`.
- Para la longitud usa **tokens del modelo** (`n_tokens`), nunca caracteres: en japonés y chino un carácter
  lleva mucha más información que en alemán.
- Para la calibración agrupa por tramos de `confidence` (por ejemplo, de 0,1 en 0,1) y compara con la exactitud real de cada tramo.

## Al informar
- Di siempre que la columna es una **predicción**, con qué modelo y commit, sobre cuántas reseñas y con qué error medido.
- No conviertas una predicción en un hecho: «el modelo predice 1 estrella» no es «el cliente estaba insatisfecho».
- Si el modelo pudo ver datos parecidos al entrenarse (fuga), dilo como limitación.
