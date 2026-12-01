---
name: amazon-reviews-data
description: Conocimiento del dataset de reseñas de Amazon en 6 idiomas (srvmishra832/multilingual-amazon-reviews-6-languages, tablas reviews y predictions): columnas, cifras de referencia, equilibrio artificial de estrellas, textos duplicados, categorías desiguales por idioma y limitaciones. Úsala siempre que la pregunta trate de estrellas, idiomas, categorías, longitud o texto de las reseñas.
---

# Dataset: reseñas de Amazon en 6 idiomas

Una fila = una reseña. Partición `train` completa del dataset de Hugging Face
`srvmishra832/multilingual-amazon-reviews-6-languages` (commit fijado en `scripts/common.py`).
Es una copia del *Multilingual Amazon Reviews Corpus* (MARC) de Amazon. La ficha no declara licencia:
úsalo solo para fines académicos y no redistribuyas los datos.

## Tablas (`data/analysis.duckdb`, abierta en solo lectura)
| Tabla | Clave | Contenido |
|---|---|---|
| `reviews` | `row_id` (1..1.200.000, orden del fichero original) | `review_id`, `product_id`, `reviewer_id`, `stars` (1-5), `review_body`, `review_title`, `language`, `product_category` |
| `predictions` | `row_id` (1 a 1 con `reviews`) | `pred_stars` (1-5), `confidence` (prob. máxima), `expected_stars` (Σ k·p_k), `n_tokens`, `truncated` |

`predictions` sale de `scripts/classify_reviews.py` con `nlptown/bert-base-multilingual-uncased-sentiment`.
Es una **predicción del modelo**, no un dato del cliente.

## Cifras de referencia (comprobadas, `results/00` a `results/04`)
| Dato | Valor |
|---|---|
| Reseñas | 1.200.000 (200.000 por idioma: de, en, es, fr, ja, zh) |
| Reseñas por idioma y estrella | **exactamente 40.000** en las 30 celdas |
| Media de estrellas | 3,000 en todos los idiomas (por construcción) |
| `review_body` nulo o vacío | 0 |
| `review_title` nulo | 43 (en 33, fr 4, zh 6) |
| Longitud mínima de `review_body` | 11 caracteres (zh); el corpus ya se filtró por longitud |
| Mediana de caracteres | de 157 · en 125 · fr 126 · es 120 · ja 73 · zh 37 |
| Reseñas con texto repetido (mismo idioma) | 13.101; 5.890 con el mismo texto y estrellas distintas |
| Categorías | 31 en de/en, 30 en el resto |

Si un cálculo tuyo contradice esta tabla, revisa el cálculo antes de seguir.

## Trampas conocidas
0. **El fichero está ordenado por idioma y después por estrellas.** `row_id` 1-40.000 = de con 1 estrella,
   40.001-80.000 = de con 2 estrellas, etc. `LIMIT N` o «las primeras filas» NO son una muestra:
   usa `USING SAMPLE reservoir(N ROWS) REPEATABLE (42)`.
1. **Equilibrio artificial.** Las estrellas están igualadas (20 % cada una) en cada idioma. No sirve para
   decir «los japoneses puntúan peor» ni para dar una media de satisfacción. Lo que sí es real: el texto
   de cada reseña y su estrella.
2. **Las categorías no están equilibradas por estrella** dentro de un idioma (en `de`, `wireless`
   tiene 24,6 % de reseñas de 1 estrella, frente al 20 % del idioma). Comparar «satisfacción» entre
   categorías mide sobre todo cómo se muestreó el corpus.
3. **La mezcla de categorías cambia por idioma.** `book` es el 31,5 % del chino y el 1,9 % del inglés.
   Cualquier comparación entre categorías se hace **dentro de cada idioma**.
4. **Textos plantilla repetidos.** En chino hay un texto de «canjear puntos» copiado 198 veces con
   estrellas 1 a 5. En francés y español, frases como «Bon rapport qualité prix» aparecen con 4-5 valores
   de estrellas. Ningún modelo puede acertarlas solo con el texto: mídelas aparte (`queries/17`).
5. **Caracteres ≠ información.** zh y ja tienen textos mucho más cortos en caracteres, pero no en
   contenido. Para la longitud usa `n_tokens` del modelo.
6. **Los identificadores llevan el idioma** (`product_de_…`, `reviewer_zh_…`) y están anonimizados:
   un mismo producto en dos idiomas tiene ids distintos. No cruces productos entre idiomas.
7. **`zh` es chino** (código `zh`), aunque la ficha del dataset diga `ch`.
8. **El modelo se entrenó con en, nl, de, fr, it, es** (según su ficha). No con ja ni zh. Compara siempre
   los dos grupos por separado.
9. **Posible fuga de datos:** la ficha del modelo no dice de dónde salen sus reseñas de entrenamiento.
   Si eran de Amazon, podría haber visto algunas de estas. Debe aparecer como limitación.

## Qué no se puede concluir con estos datos
- Satisfacción real por idioma, país o categoría (por el muestreo equilibrado).
- Evolución temporal: no hay fecha.
- Nada sobre productos concretos: están anonimizados y no tienen nombre.
