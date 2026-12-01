# Proyecto: ¿entiende una IA igual las reseñas de Amazon en 6 idiomas?

## Contexto
- Pregunta y subpreguntas: `question.md`. Informe final: `report.md`.
- Datos: `data/analysis.duckdb` (no está en Git; se crea con los scripts del README).
  - `reviews`: 1.200.000 reseñas, clave `row_id`. Texto en `review_body`, etiqueta real en `stars`.
  - `predictions`: una predicción del modelo por `row_id` (`pred_stars`, `confidence`, `n_tokens`, `truncated`).
- Detalles del dataset y sus trampas: skill `amazon-reviews-data`. Cómo medir el modelo: skill `evaluar-clasificador-texto`.
- Ejecuta siempre con `uv run scripts/<script>.py` desde la raíz del repositorio. No instales paquetes con pip.

## Reglas de trabajo (síguelas siempre)

1. **No compares satisfacción entre idiomas ni entre categorías.**
   Motivo: hay exactamente 40.000 reseñas de cada estrella en cada idioma (`results/01`). La media es 3,0 por diseño.
   Una «media de estrellas por idioma» mide el muestreo del corpus, no a los clientes.

2. **Cada cifra va con su n y sale de un fichero de `results/`.**
   Motivo: el enunciado lo exige y en el seminario la IA dio porcentajes «de memoria» que no cuadraban.
   Si una cifra no está en `results/*.csv`, no va al informe: primero se guarda la consulta en `queries/`.

3. **La exactitud se compara con dos referencias: el 20 % del azar y la ficha del modelo.**
   Motivo: con 5 clases equilibradas un 40 % puede parecer bajo y es el doble del azar. La ficha declara
   un 58-67 % exacto y un 93-95 % a ±1 en sus propios datos. Sin referencia, el número no dice nada.

4. **Separa siempre los idiomas vistos en el entrenamiento (de, en, es, fr) de los no vistos (ja, zh).**
   Motivo: la ficha del modelo lista en, nl, de, fr, it, es. Una media global de los 6 idiomas esconde que
   en ja/zh el modelo trabaja fuera de lo que conoce.

5. **Las comparaciones por categoría o longitud se hacen dentro de cada idioma, con n ≥ 1000 por grupo.**
   Motivo: `book` es el 31,5 % del chino y el 1,9 % del inglés (`results/03`). Una categoría «falla más» en
   global solo porque está llena de reseñas chinas. Con n < 1000 el intervalo de confianza supera ±3 puntos.

6. **La longitud se mide en tokens del modelo (`n_tokens`), no en caracteres.**
   Motivo: la mediana es de 37 caracteres en chino y de 157 en alemán (`results/00`), pero una reseña china
   corta no tiene menos contenido. Comparar caracteres entre idiomas es un formato engañoso.

7. **Los textos repetidos con estrellas distintas se analizan aparte y se mencionan como límite.**
   Motivo: 5.890 reseñas comparten texto con otra de distinta estrella (`results/02`); en chino una plantilla
   de «canjear puntos» se repite 198 veces con 1 a 5 estrellas. Son errores que ningún modelo de texto puede evitar.

8. **La columna `pred_stars` es una predicción, no un dato.**
   Motivo: viene de un modelo con error medido. Nunca escribas «el cliente estaba insatisfecho» a partir de
   `pred_stars`. Di «el modelo predice…» y da su error en ese grupo.

9. **Claude no clasifica textos leyéndolos.** Las predicciones salen solo de `scripts/classify_reviews.py`.
   Motivo: leer reseñas a mano no escala a 1,2 M, gasta cuota y no se puede repetir.

10. **SQL en DuckDB, base en solo lectura, consultas guardadas y repetibles.**
    Motivo: el análisis lo tiene que repetir otra persona.
    - Una consulta por fichero en `queries/NN_nombre.sql`, con un comentario de qué subpregunta responde,
      `ORDER BY` completo, decimales redondeados en el SQL y sin rutas absolutas.
    - Nunca traigas la tabla entera a pandas: a Python solo vuelven agregados.
    - Tras cambiar una consulta: `uv run scripts/reproduce.py` y después `--check`.

11. **Cuadra cada resultado por otro camino antes de darlo por bueno.**
    Motivo: un `JOIN` mal hecho puede duplicar o perder filas sin dar error.
    `queries/10` comprueba que hay una predicción por reseña y `queries/18` recalcula la exactitud desde la
    matriz de confusión. Si no cuadran, para y avisa.

12. **Nunca uses las primeras N filas como muestra.** Para probar, usa una muestra aleatoria con semilla
    (`USING SAMPLE reservoir(N ROWS) REPEATABLE (42)` en una subconsulta).
    Motivo: el fichero está ordenado por idioma y estrella. Las filas 1-40.000 son alemán de 1 estrella.
    Una prueba con las 5.000 primeras dio un 71,5 % de acierto cuando el real es 50,49 % (ver `report.md`, sección 6).

## Formato de respuesta
- Primero la respuesta en 2-3 líneas; después la tabla con n; después las limitaciones.
- Termina con «Qué no sé / qué conviene verificar».
- Si la IA (tú) se equivoca y se detecta, añádelo a la sección de errores de `report.md`.
