# ¿Entiende una IA igual las reseñas de Amazon en 6 idiomas?

Práctica «Tu analista de Big Data con IA». Se analizan **las 1.200.000 reseñas** de la partición `train` de
[`srvmishra832/multilingual-amazon-reviews-6-languages`](https://huggingface.co/datasets/srvmishra832/multilingual-amazon-reviews-6-languages)
(alemán, inglés, español, francés, japonés y chino). Un modelo de Hugging Face
([`nlptown/bert-base-multilingual-uncased-sentiment`](https://huggingface.co/nlptown/bert-base-multilingual-uncased-sentiment))
predice las estrellas leyendo solo el texto y DuckDB mide dónde acierta y dónde falla. No se usan muestras.

- Pregunta y subpreguntas: [question.md](question.md)
- Informe con resultados, limitaciones y errores de la IA: [report.md](report.md)
- Reglas para Claude: [CLAUDE.md](CLAUDE.md) · Skills: [.claude/skills/](.claude/skills/)

## Requisitos
- [Git](https://git-scm.com/downloads), [uv](https://docs.astral.sh/uv/getting-started/installation/) y [Claude Code](https://code.claude.com/docs/en/setup).
- Unos 6 GB libres: 3 GB de PyTorch con CUDA, 0,7 GB del modelo y 0,6 GB de datos.
- **Recomendado: GPU NVIDIA.** Con una RTX 4050 portátil la clasificación completa tarda unos 20 minutos.
  Sin GPU funciona igual en CPU, pero tarda varias horas (unas 50-100 reseñas por segundo).
  En macOS se instala PyTorch normal, sin CUDA.

## Repetir el análisis paso a paso
Todos los comandos se ejecutan **desde la raíz del repositorio**.

**1. Instalar Python y las librerías** (versiones exactas de `uv.lock`):
```bash
uv sync
```

**2. Descargar los datos y crear la base DuckDB.** Descarga 205 MB y crea `data/analysis.duckdb` con la tabla `reviews` (1.200.000 filas):
```bash
uv run scripts/download_data.py
```

**3. Clasificar todas las reseñas con el modelo.** Crea la tabla `predictions`. Si se interrumpe, al relanzarlo sigue por donde iba:
```bash
uv run scripts/classify_reviews.py
```
- Para una prueba rápida antes de lanzar el millón: `uv run scripts/classify_reviews.py --limit 2000`.
- Para medir cuánto cambia fp16 frente a fp32: `uv run scripts/classify_reviews.py --check-precision 20000`.

**4. Ejecutar todas las consultas y comprobar que salen los mismos resultados:**
```bash
uv run scripts/reproduce.py --check
```
Tiene que terminar en `REPRODUCIBLE`. Para regenerar `results/` y las huellas tras cambiar una consulta, quita `--check`.

**5. Recalcular las cifras principales sin SQL** (pyarrow + numpy) y compararlas con `results/11`:
```bash
uv run scripts/verify_metrics.py
```
Tiene que terminar en `COINCIDE CON EL SQL`.

**6. (Opcional) Perfil de las tablas:**
```bash
uv run scripts/profile_dataset.py
```
```bash
uv run scripts/profile_dataset.py --table predictions
```

### Nota sobre la reproducibilidad de las predicciones
Las consultas `00`-`04` solo usan los datos originales y dan siempre el mismo resultado byte a byte.
Las consultas `10`-`18` usan las predicciones. En GPU con fp16, una GPU o un driver distinto puede cambiar
alguna predicción dudosa: en la prueba, 6 de 20.000 reseñas al azar cambiaban entre fp16 y fp32 (`results/precision_check.txt`).
Si `--check` falla solo en `10`-`18`, compara las cifras de `results/`. Deberían variar en centésimas como mucho.
Para una ejecución exactamente determinista en CPU usa `--fp32`.

## Usar Claude Code con este proyecto
1. Abre Claude Code **en la raíz del repositorio**, para que lea `CLAUDE.md` y las skills:
   ```bash
   claude
   ```
2. Servidor MCP de DuckDB (solo lectura): copia la plantilla y vuelve a abrir Claude Code.
   ```bash
   cp .mcp.json.example .mcp.json
   ```
   La plantilla usa la ruta relativa `data/analysis.duckdb` y `mcp-server-motherduck@1.1.0`, que es
   **solo lectura por defecto** porque no lleva `--read-write`. `--ephemeral-connections` deja el fichero
   sin bloquear para que los scripts puedan escribir en él mientras Claude está abierto.
   `.mcp.json` está en `.gitignore`.

## Estructura
| Ruta | Contenido |
|---|---|
| `question.md` | Pregunta de investigación y 6 subpreguntas |
| `CLAUDE.md` | 12 reglas de trabajo, cada una con su motivo en los datos |
| `.claude/skills/amazon-reviews-data/` | Skill del dataset: columnas, cifras de referencia, trampas y límites |
| `.claude/skills/evaluar-clasificador-texto/` | Skill de método: cómo medir un clasificador de texto |
| `.mcp.json.example` | Servidor MCP de DuckDB en solo lectura, sin rutas personales |
| `scripts/common.py` | Rutas, dataset y modelo con su commit fijado |
| `scripts/download_data.py` | Descarga y creación de la tabla `reviews` |
| `scripts/classify_reviews.py` | Clasificación completa con el modelo → tabla `predictions` |
| `scripts/reproduce.py` | Ejecuta `queries/*.sql`, guarda `results/*.csv` y comprueba huellas |
| `scripts/profile_dataset.py` | Perfil de columnas (nulos, vacíos, distintos) |
| `scripts/verify_metrics.py` | Recalcula exactitud, ±1 y MAE sin SQL y los compara con `results/11` |
| `queries/` | 15 consultas SQL: `0x` datos, `1x` evaluación del modelo y verificaciones |
| `results/` | Un CSV por consulta, `fingerprints.json` y la prueba de precisión |
| `report.md` | Informe final |

Los datos (`data/`) **no se suben**: se recrean con los pasos 2 y 3.
Dataset sin licencia declarada (copia del *Multilingual Amazon Reviews Corpus*): uso académico.
Modelo con licencia MIT.
