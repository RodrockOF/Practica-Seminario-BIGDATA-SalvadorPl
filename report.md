# ¿Entiende una IA igual las reseñas de Amazon en 6 idiomas?

## 1. Respuesta corta
**No.** Leyendo solo el texto, el modelo `nlptown/bert-base-multilingual-uncased-sentiment` acierta las estrellas
exactas en el **56-59 %** de las reseñas en alemán, inglés, español y francés (n = 200.000 por idioma), pero solo en el
**35 % en japonés y el 38 % en chino** (n = 200.000 cada uno). Esos son los dos idiomas con los que no se entrenó.
A ±1 estrella pasa del **93 % al 74-75 %**. En chino, además, el modelo **infravalora** sistemáticamente:
sesgo de -0,63 estrellas, y en las reseñas de 5 estrellas predice de media 1,37 estrellas menos.
Los fallos dentro de un mismo idioma dependen mucho más de la estrella real (las intermedias se confunden)
que de la longitud o la categoría.

## 2. Datos
- **Origen:** Hugging Face `srvmishra832/multilingual-amazon-reviews-6-languages`, commit `190acc6`.
  Partición `train` **completa**: **1.200.000 reseñas**, 200.000 por idioma (de, en, es, fr, ja, zh). No se usó ninguna muestra.
  La ficha no declara licencia (es una copia del *Multilingual Amazon Reviews Corpus*): uso académico, datos no redistribuidos.
- **Modelo:** `nlptown/bert-base-multilingual-uncased-sentiment`, commit `8f6f4e3`, licencia MIT. Entrenado según su ficha
  con reseñas en en, nl, de, fr, it y es. Aplicado a las 1.200.000 reseñas en una GPU RTX 4050 (fp16, unas 1.060 reseñas/s, ~20 min).
  Solo lee `review_body`, nunca las estrellas.
- **Calidad** (`results/00`, `results/02`): 0 textos nulos o vacíos; 43 títulos nulos (no se usan);
  `review_id` único en las 1.200.000 filas; 13.101 reseñas comparten el texto exacto con otra del mismo idioma.
- **Cobertura del modelo** (`results/10`): 1.200.000 predicciones unidas, 0 reseñas sin predicción.
  1.003 reseñas (0,084 %) superan 512 tokens y se truncaron: 730 en ja, 129 en zh, 64 en en, 49 en de, 21 en fr y 10 en es.

### Lo que el diseño del dataset impide concluir
Hay **exactamente 40.000 reseñas de cada estrella en cada idioma** (`results/01`, las 30 celdas) y la media de estrellas es
3,000 en todos (`results/00`). Por eso **no** se compara la satisfacción entre idiomas ni entre categorías. Además, las categorías
no están equilibradas por estrella: en alemán, `wireless` tiene un 24,64 % de reseñas de 1 estrella frente al 20 % del idioma
(n = 19.964, `results/04`). Su mezcla también cambia mucho por idioma: `book` es el 31,53 % del chino y el 1,88 % del inglés (`results/03`).

## 3. Método
1. `scripts/download_data.py`: descarga y crea la tabla `reviews`.
2. `scripts/classify_reviews.py`: predice de 1 a 5 estrellas para cada reseña y crea la tabla `predictions`.
3. `scripts/reproduce.py`: ejecuta en orden las consultas de `queries/` sobre la base en solo lectura y guarda `results/*.csv` con sus huellas.

| Consulta | Subpregunta | Qué calcula |
|---|---|---|
| `00_perfil_base` | 1 | Filas, ids, nulos, vacíos y longitud por idioma |
| `01_reparto_idioma_estrella` | 1 | Reseñas por idioma × estrella |
| `02_textos_duplicados` | 1 | Textos repetidos, y repetidos con estrellas distintas |
| `03_categorias_por_idioma` | 5 | Peso de cada categoría en cada idioma |
| `04_categoria_por_estrella` | 1 | % de 1 y de 5 estrellas por categoría (n ≥ 1000) |
| `10_cobertura_predicciones` | — | Una predicción por reseña; tokens y truncados |
| `11_acierto_por_idioma` | 2 | Exactitud (con IC 95 %), ±1, MAE y sesgo |
| `12_matriz_confusion` | 3 | Matriz real × predicha por idioma |
| `13_acierto_por_estrella` | 3 | Acierto por estrella real |
| `14_acierto_por_longitud` | 4 | Acierto por tramos de tokens |
| `15_acierto_por_categoria` | 5 | Diferencia frente a la media del idioma (n ≥ 1000) |
| `16_calibracion_confianza` | 6 | Confianza media frente a acierto real |
| `17_duplicados_vs_acierto` | 1, 2 | Acierto en textos únicos o repetidos |
| `18_cuadre_totales` | verificación | Recalcula totales y exactitud desde la matriz |
| `19_ejemplos_errores_graves` | verificación | 18 errores graves (3 por idioma) para revisar a mano |

Referencias para interpretar la exactitud: **20 %** acertando al azar (5 clases equilibradas) y lo que declara la
ficha del modelo sobre sus propios datos: 58-67 % exacto y 93-95 % a ±1.

## 4. Resultados

### 4.1 Acierto por idioma (subpregunta 2), `results/11`
| Idioma | Visto en entrenamiento | n | % exacto (IC 95 %) | % a ±1 | MAE | Sesgo |
|---|---|---|---|---|---|---|
| de | sí | 200.000 | 59,44 (±0,22) | 93,23 | 0,492 | +0,012 |
| en | sí | 200.000 | 57,76 (±0,22) | 92,97 | 0,512 | -0,049 |
| es | sí | 200.000 | 56,06 (±0,22) | 92,91 | 0,528 | -0,050 |
| fr | sí | 200.000 | 56,58 (±0,22) | 93,31 | 0,517 | -0,032 |
| ja | **no** | 200.000 | **35,14** (±0,21) | **75,07** | 1,005 | -0,071 |
| zh | **no** | 200.000 | **37,93** (±0,21) | **74,30** | 0,998 | **-0,629** |
| Total | | 1.200.000 | 50,49 (±0,09) | 86,96 | 0,675 | -0,137 |

- En los 4 idiomas vistos, el resultado se acerca a lo que declara la ficha sobre sus propios datos: de 61 → 59,44 %,
  fr 59 → 56,58 %, es 58 → 56,06 % (entre 1,6 y 2,4 pp por debajo). En inglés queda 9,2 pp por debajo (67 → 57,76 %).
  El acierto a ±1 (~93 %) sí coincide con el 93-95 % declarado.
- En ja y zh el modelo sigue por encima del azar (35-38 % frente a 20 %), pero duplica el error medio (MAE ~1,0 frente a ~0,5).
- **La media global (50,49 %) no describe ningún idioma:** está entre los dos grupos.

### 4.2 Por estrella real (subpregunta 3), `results/13` y `results/12` (n = 40.000 por celda)
- En de/en/es/fr los extremos se aciertan mucho mejor (1 estrella: 70-75 %; 5 estrellas: 69-81 %) que las intermedias
  (2, 3 y 4 estrellas: 45-49 %). Casi todos los errores son a una estrella: en alemán, de las reseñas de 4 estrellas,
  el 27,65 % se predice como 5 y el 18,34 % como 3.
- **Chino:** acierta el 75,24 % de las reseñas de 1 estrella, pero solo el 18,28 % de las de 4 y el 36,28 % de las de 5.
  De las reseñas reales de 5 estrellas, el 11,57 % se predicen como 1 estrella (n = 40.000). Esta tendencia a puntuar
  hacia abajo produce el sesgo de -0,629.
- **Japonés:** el error se reparte en las dos direcciones. Las reseñas de 1 estrella suben (sesgo +1,091) y las de 5 bajan
  (-1,296). El modelo tiende a predecir 3 estrellas, el valor central.

### 4.3 Longitud en tokens (subpregunta 4), `results/14`
- En de/en/es/fr el acierto sube con la longitud: en alemán, del 54,98 % (≤16 tokens, n = 29.022) al 61,83 % (65-128 tokens, n = 40.659).
  Cuidado: los textos cortos tienen más reseñas positivas (media real 3,33 frente a 2,88), así que el efecto mezcla longitud y estrella.
- En **japonés** el acierto es plano (34,65-35,90 % en los tramos con n ≥ 30.000): un texto más largo no ayuda a un modelo que no entiende el idioma.
- En **chino** sube del 36,16 % (17-32 tokens, n = 75.303) al 44,87 % (129-512, n = 9.000), pero la media real baja de 3,18 a 2,59.
  Como el modelo acierta más las reseñas de 1 estrella, parte de esa mejora se debe a la estrella y no a la longitud.
- Los tramos de reseñas truncadas tienen n entre 10 y 730: no se sacan conclusiones de ellos.

### 4.4 Categorías (subpregunta 5), `results/15`
De 167 grupos idioma × categoría con n ≥ 1000, **45** se separan de la media de su idioma más de 2 errores estándar (24 por debajo).
Las diferencias son pequeñas comparadas con las que hay entre idiomas:
| Idioma | Peor categoría | n | % exacto | Diferencia con su idioma |
|---|---|---|---|---|
| zh | shoes | 9.877 | 33,51 | -4,42 pp |
| fr | grocery | 1.373 | 53,02 | -3,56 pp |
| de | watch | 1.706 | 56,45 | -2,99 pp |
| en | apparel | 15.951 | 54,87 | -2,89 pp |

La mayor diferencia positiva es `jewelry` en chino: 44,68 %, +6,75 pp, n = 1.560. Se cumple la hipótesis de que la
categoría influye, pero mucho menos que el idioma (24,3 pp entre de y ja).

### 4.5 Confianza (subpregunta 6), `results/16`
- En de/en/es/fr la confianza está **bien calibrada**: en alemán, con confianza 0,9-1,0 (n = 18.425) acierta el 94,17 %;
  con 0,4-0,5 (n = 43.236), el 43,46 %. La confianza sirve para saber cuándo fiarse.
- En **chino** el modelo está **sobreconfiado**: en el tramo 0,5-0,6 (n = 29.841) declara un 54,34 % y acierta el 45,96 %.
- En **japonés** casi nunca está seguro: el tramo más poblado es 0,3-0,4 (n = 89.769), donde acierta el 29,96 %.
  Solo 126 reseñas japonesas pasan de 0,9.

### 4.6 Textos repetidos (subpreguntas 1 y 2), `results/02` y `results/17`
- 5.890 reseñas (0,49 %) tienen exactamente el mismo texto que otra con distinta estrella. En chino, una plantilla de
  «canjear puntos» aparece 198 veces con las 5 estrellas. Ningún modelo que lea solo el texto puede acertarlas todas.
- En esas reseñas el acierto baja al 48-50 % en de/en/es/fr (n = 510-1.654 por idioma). Como son pocas (como mucho el 0,83 % de un idioma: 1.654 de 200.000 en español),
  apenas cambian la exactitud del idioma: alemán con textos únicos, 59,46 %, frente a 59,44 % en total.

## 5. Cómo se ha comprobado cada resultado
| Comprobación | Resultado |
|---|---|
| Una predicción por reseña (`results/10`) | 1.200.000 / 1.200.000, 0 sin predicción |
| Exactitud recalculada desde la diagonal de la matriz de confusión (`results/18`) | Igual a `results/11` en los 7 grupos; `cuadra = true` |
| Exactitud, ±1 y MAE recalculados **sin SQL**, con pyarrow + numpy (`scripts/verify_metrics.py` → `results/verify_metrics.txt`) | «COINCIDE CON EL SQL» en los 7 grupos |
| Reproducibilidad (`uv run scripts/reproduce.py --check`) | REPRODUCIBLE (15 consultas) |
| Muestra aleatoria con semilla de 5.000 reseñas antes del millón (`results/precision_check.txt`) | 50,9 %, coherente con el 50,49 % del total |
| fp16 frente a fp32 sobre 20.000 reseñas al azar (`results/precision_check.txt`) | 6 predicciones distintas (0,030 %) |
| Lo declarado en la ficha del modelo | de/es/fr entre 1,6 y 2,4 pp por debajo; en, 9,2 pp por debajo; ±1 coincide (~93 %) |
| Revisión a mano de 18 errores graves (\|predicha − real\| ≥ 3), 3 por idioma (`results/19`) | Ver abajo |

**Revisión a mano (n = 18, orientativa, no generalizable).** En 4 de las 12 reseñas de de/en/es/fr, **la estrella real
contradice el texto**. Por ejemplo, «Wunderschöne Film habe lange gesucht» tiene 1 estrella, y una reseña francesa
muy positiva sobre una campana extractora también tiene 1. En esos casos el «error» es de la etiqueta. En cambio, en 5 de las 6 de ja/zh el texto es claro y
el modelo falla: «正解でした» («fue un acierto») con 5 estrellas se predice 2. Esto apoya que el problema en ja/zh es del modelo
y no de los datos. Esta lectura la hizo Claude y conviene que la confirme una persona que lea japonés y chino.

## 6. Errores de la IA detectados y corregidos
| Qué hizo mal la IA | Cómo se detectó | Qué se cambió para que no vuelva a pasar |
|---|---|---|
| La prueba rápida (`--limit 5000`) clasificaba las **5.000 primeras filas** y dio un **71,5 %** de acierto. Estuvo a punto de interpretarse como posible fuga de datos, porque supera el 61 % que declara la ficha para alemán. | Al terminar el millón, el alemán completo daba 59,44 %. Al mirar qué había en las primeras filas: las 5.000 eran **alemán de 1 estrella** (el fichero está ordenado). El 71,5 % coincide con el 71,10 % de esa celda (`results/13`). | `--limit` y `--check-precision` usan ahora `USING SAMPLE reservoir(N) REPEATABLE (42)`. Con la muestra aleatoria: 50,9 %. Regla 12 en `CLAUDE.md` y trampa 0 en la skill del dataset. |
| La comprobación fp16/fp32 se hizo primero sobre las mismas 20.000 primeras filas (7 distintas). | Mismo motivo. | Repetida al azar: 6 distintas (0,030 %). Las dos versiones quedan en `results/precision_check.txt`. |
| Al redactar este informe, la IA escribió tres cifras que no salían de `results/`: «21 pp» entre de y ja (son 24,3), «de/es/fr dentro de lo declarado» (están 1,6-2,4 pp por debajo) y un peso de los textos repetidos de «≤ 1,4 %» (es ≤ 0,83 %). | Repasando cada cifra del informe contra su CSV antes de darlo por terminado. | Corregidas. La regla 2 de `CLAUDE.md` ya lo exigía; el repaso cifra a cifra es obligatorio antes de cerrar el informe. |
| En `02_textos_duplicados` y `18_cuadre_totales`, las sumas salían como decimales (`200000.0`). | Al leer los CSV. `sum()` de DuckDB devuelve HUGEINT y pandas lo pasa a float. | `::BIGINT` en el SQL. |
| Etiquetas con comas en `17_duplicados_vs_acierto` («repetido, mismas estrellas»): el CSV las entrecomillaba y se leía mal en la consola. | Al revisar la salida con `column -t`. | Se cambiaron las comas por guiones. |
| El primer borrador de `18_cuadre_totales` tenía una subconsulta correlacionada dentro de un `ROLLUP`, que DuckDB no admite. | Al revisar el SQL antes de ejecutarlo. | Se reescribió con dos CTE unidas por idioma. |

## 7. Limitaciones
- **Posible fuga de datos:** la ficha del modelo no dice de dónde salen sus reseñas de entrenamiento. Si fueran de Amazon,
  el acierto en de/en/es/fr podría estar inflado. No se ha podido comprobar.
- **Las estrellas reales tienen ruido:** la revisión manual encontró etiquetas que contradicen el texto. El techo de acierto
  alcanzable no es el 100 %, pero con estos datos no se puede medir cuánto ruido hay.
- **Un solo modelo:** la conclusión se refiere a este modelo de 2020, no a «la IA» en general. Un modelo entrenado
  con japonés y chino podría no tener esta brecha.
- **Un solo commit del dataset y del modelo**, ambos fijados en `scripts/common.py`.
- **Reproducibilidad en otro hardware:** fp16 en GPU cambia un 0,03 % de las predicciones frente a fp32. En otra GPU, las huellas
  de las consultas `10`-`19` pueden no coincidir aunque las cifras varíen solo en centésimas. Las consultas `00`-`04` sí coinciden siempre.
- **Longitud y estrella están mezcladas:** no se ha separado el efecto de la longitud del de la estrella en cada tramo.
- **No se puede concluir nada sobre satisfacción** por idioma, país o categoría: el corpus está equilibrado por diseño.

## 8. Cómo reproducirlo
```bash
uv sync
uv run scripts/download_data.py
uv run scripts/classify_reviews.py
uv run scripts/reproduce.py --check
uv run scripts/verify_metrics.py
```
Entorno: Python 3.12, DuckDB 1.5.6, PyTorch 2.11 con CUDA 12.8 y transformers 5.24 (versiones exactas en `uv.lock`).
Las huellas de cada consulta están en `results/fingerprints.json`.
