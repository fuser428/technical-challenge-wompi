# technical-challenge-wompi

Solución reproducible para la prueba técnica de Científico de Datos de Wompi.

## Prototipo y arquitectura productiva

El prototipo implementado se ejecuta localmente. Incluye validación de datos, ingeniería de variables, entrenamiento y evaluación, exportación del pipeline con sus metadatos e inferencia batch sobre archivos CSV.

La arquitectura productiva propuesta describe la operación semanal. Contempla orquestación, registro y aprobación de modelos, almacenamiento histórico de predicciones, seguimiento del desempeño con etiquetas que llegan después y monitoreo de cambios en los datos. El despliegue de esos componentes forma parte del trabajo futuro. [Diagrama Mermaid](docs/architecture.mmd) · [Diagrama en PDF](docs/architecture.pdf)

## Datos

El archivo `challenge_train.csv` debe colocarse localmente en:

```text
data/challenge_train.csv
```

## Entorno y dependencias

El proyecto fue desarrollado y validado con Python 3.12.2. Se recomienda utilizar esta versión para garantizar la mayor compatibilidad con el pipeline serializado.

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
## Estructura principal

```text
technical-challenge-wompi/
├── configs/
│   └── model_config.json
├── data/
├── docs/
│   ├── architecture.mmd
│   ├── architecture.pdf
│   └── data_dictionary.md
├── models/
├── notebooks/
│   └── 01_data_exploration.ipynb
├── reports/
├── skills/
├── src/
│   ├── __init__.py
│   ├── artifacts.py
│   ├── features.py
│   ├── train.py
│   └── predict.py
├── tests/
│   ├── test_features.py
│   ├── test_train.py
│   └── test_predict.py
├── AGENTS.md
├── README.md
└── requirements.txt
```

## Entrenamiento

El modelo se puede reproducir desde la terminal sin ejecutar el notebook:

```bash
python -m src.train \
  --input data/challenge_train.csv \
  --config configs/model_config.json \
  --output-dir models/retrained_model
```
El entrenamiento genera un nuevo artefacto dentro de models/retrained_model/, sin sobrescribir el modelo aprobado incluido en el repositorio.

Los hiperparámetros y las métricas históricas del estudio de Optuna se encuentran versionados en [configs/model_config.json](configs/model_config.json). El comando usa los hiperparámetros fijos y conserva los resultados del estudio como referencia cuando coinciden con los parámetros elegidos.

El entrenamiento utiliza una separación estratificada 80/20 y una semilla fija de 42.

Se verificó que el modelo reentrenado reproduce las métricas, las predicciones y las probabilidades del modelo aprobado.

El entrenamiento y el notebook comparten el exportador de [`src/artifacts.py`](src/artifacts.py). El módulo construye metadatos con un esquema común, calcula el SHA-256 del pipeline y rechaza destinos ocupados. El notebook exporta en `reports/generated/notebook_model/` y el entrenamiento usa `--output-dir`.

### Experimentación

El análisis exploratorio, el benchmark de modelos, la ingeniería de variables y la optimización con Optuna están documentados en:

[Notebook de análisis y modelado](notebooks/01_data_exploration.ipynb)

Para abrirlo:

```bash
jupyter notebook notebooks/01_data_exploration.ipynb
```

### Experimento con TF-IDF

Añadir TF-IDF de `description` a la regresión logística estructurada elevó el macro F1 de `0.4489` a `0.5057` en validación cruzada, con los mismos folds y la misma configuración del clasificador. El resultado muestra que el texto aportó señal en ese experimento.

Se eligió el XGBoost estructurado con ingeniería de variables y Optuna, cuyo macro F1 medio en validación cruzada fue de `0.6315`. La decisión también tuvo en cuenta el riesgo de fuga de información cuando un anuncio revela el rango de precio y la complejidad adicional de mantener un pipeline de texto.

## Modelo final

El modelo final es un pipeline de XGBoost que incluye:

1. Ingeniería de variables geográficas e inmobiliarias.
2. Imputación de valores faltantes.
3. Transformación y escalamiento de variables numéricas.
4. Codificación de variables categóricas.
5. Optimización de hiperparámetros con Optuna.
6. Clasificación de `priceRange`.

El pipeline entrenado se encuentra en:

```text
models/price_range_xgboost_pipeline.joblib
```

Los metadatos del modelo se encuentran en:

```text
models/price_range_xgboost_metadata.json
```

El JSON versiona el esquema e incluye las variables esperadas (`base_features`), las etiquetas (`target_order`), los parámetros, las métricas y el SHA-256 del `.joblib`. Las exportaciones nuevas registran las versiones de Python y las dependencias principales al exportar. Para el modelo aprobado se registra el entorno en el que se verificó el artefacto existente.

## Inferencia

Para generar predicciones sobre un archivo CSV:

```bash
python src/predict.py \
  --input data/challenge_train.csv \
  --output predictions/sample_predictions.csv
```

También se puede especificar un modelo diferente y su JSON:

```bash
python src/predict.py \
  --input ruta/entrada.csv \
  --output ruta/predicciones.csv \
  --model ruta/modelo_pipeline.joblib \
  --metadata ruta/modelo_metadata.json
```

Sin `--metadata`, se busca el JSON junto al modelo. Por ejemplo, `modelo_pipeline.joblib` usa `modelo_metadata.json`. Antes de deserializar, la inferencia comprueba que el SHA-256 del archivo coincide con el registrado en el JSON. Carga artefactos `joblib` y sus metadatos únicamente de fuentes confiables.

### Entrada

El CSV debe contener las variables de `base_features`. Para el modelo aprobado son:

- `city`
- `homeType`
- `latitude`
- `longitude`
- `garageSpaces`
- `hasSpa`
- `yearBuilt`
- `numOfPatioAndPorchFeatures`
- `lotSizeSqFt`
- `avgSchoolRating`
- `MedianStudentsPerTeacher`
- `numOfBathrooms`
- `numOfBedrooms`

La columna `uid` es opcional y se conserva para trazabilidad. Las columnas `description` y `priceRange`, si están presentes, no se utilizan durante la inferencia.

### Salida

El archivo de predicciones contiene:

- `uid`, cuando está disponible;
- `priceRange_prediction`;
- `prediction_confidence`;
- una columna `prob_<rango>` por etiqueta en `target_order`.

La etiqueta en la posición `i` de `target_order` corresponde a la clase entera `i`. La inferencia valida `classes_` y ordena las columnas de `predict_proba` según esa correspondencia.

## Resultados del modelo final

La evaluación se realizó sobre un conjunto de prueba de 1,998 registros.

| Métrica | Valor |
|---|---:|
| Accuracy | 0.6456 |
| Balanced accuracy | 0.6425 |
| Macro F1 | 0.6512 |
| Log loss | 0.8788 |
| Ordinal MAE | 0.4014 |
| Quadratic weighted kappa | 0.8404 |

El mejor desempeño por clase se obtuvo en `650000+`, con un F1 de `0.7901`. La clase más difícil fue `350000-450000`, con un F1 de `0.5550`.

Los errores se concentran principalmente entre rangos de precio adyacentes, lo cual es consistente con la naturaleza ordinal de `priceRange`.

## Pruebas automatizadas

El proyecto incorpora 26 pruebas automatizadas mediante `unittest`, distribuidas de la siguiente manera:

| Componente | Pruebas |
|---|---:|
| Ingeniería de variables | 5 |
| Inferencia | 12 |
| Entrenamiento y exportación | 9 |
| **Total** | **26** |

Las pruebas comprueban:

- Cálculo correcto de las variables derivadas.
- Conservación de las referencias geográficas durante la inferencia.
- Validación del esquema de entrada.
- Manejo de denominadores iguales a cero.
- Generación de predicciones y probabilidades válidas.
- Conservación del identificador `uid`.
- Entrenamiento y serialización del pipeline, incluido el rechazo de destinos ocupados.
- Rechazo de metadatos incompatibles y correspondencia entre clases y probabilidades con un orden alternativo.

Para ejecutar todas las pruebas:

```bash
python -m unittest discover -s tests -v
```

Las pruebas utilizan datos sintéticos y no requieren el dataset original.

La última ejecución local verificada registró **26 de 26 pruebas exitosas**.

## Limitaciones

- El dataset contiene aproximadamente diez mil registros.
- El objetivo corresponde a rangos discretos y no a un precio continuo.
- El EDA supervisado exploró asociaciones con `priceRange` en todo el dataset antes de la partición. Esas observaciones pudieron influir en el diseño de variables, aunque el preprocesamiento se ajustó dentro de los folds de entrenamiento.
- Durante el desarrollo se evaluaron varias alternativas sobre el mismo conjunto de prueba. El criterio de Optuna fue el macro F1 de validación cruzada sobre entrenamiento, y las métricas finales corresponden a un conjunto de prueba consultado en iteraciones previas.
- Austin concentra el 98.98 % de los registros. La partición aleatoria estratificada estima el desempeño dentro de esta muestra y deja sin verificar la generalización a otros períodos o regiones.
- Las probabilidades del clasificador carecen de calibración explícita. `prediction_confidence` representa la mayor probabilidad estimada por el modelo para cada fila.
- La clase `350000-450000` presenta mayor dificultad de separación.

## Declaración de uso de inteligencia artificial

Se utilizaron ChatGPT y Codex integrado en Visual Studio Code como herramientas de asistencia durante el desarrollo. El flujo de trabajo se estructuró mediante las skills versionadas en el repositorio, que orientaron la generación de código, la experimentación, la documentación y las revisiones técnicas. Las propuestas fueron evaluadas con mi criterio profesional, ejecutadas y verificadas en el entorno local antes de su incorporación al repositorio.

| Skill | Entregable | Archivos |
|---|---|---|
| [`statistical-eda`](skills/statistical-eda/SKILL.md) | Validación inicial, perfiles de variables y análisis exploratorio | [Notebook, secciones 1 y 2](notebooks/01_data_exploration.ipynb), [diccionario de datos](docs/data_dictionary.md) |
| [`ml-modeling`](skills/ml-modeling/SKILL.md) | Baselines, experimento TF-IDF, benchmark y selección de hiperparámetros | [Notebook, secciones 3 a 8](notebooks/01_data_exploration.ipynb), [configuración del modelo](configs/model_config.json) |
| [`ml-evaluation`](skills/ml-evaluation/SKILL.md) | Métricas finales, resultados por clase y matriz de confusión | [Notebook, sección 9](notebooks/01_data_exploration.ipynb), [metadatos del modelo](models/price_range_xgboost_metadata.json) |
| [`ml-software-engineering`](skills/ml-software-engineering/SKILL.md) | Ingeniería de variables, comandos de entrenamiento e inferencia, exportación y pruebas | [`src/features.py`](src/features.py), [`src/train.py`](src/train.py), [`src/predict.py`](src/predict.py), [`src/artifacts.py`](src/artifacts.py), [pruebas](tests/) |
| [`mlops-architect`](skills/mlops-architect/SKILL.md) | Diseño propuesto para inferencia semanal, versionamiento y monitoreo | [Diagrama Mermaid](docs/architecture.mmd), [diagrama en PDF](docs/architecture.pdf) |
| [`ml-technical-reviewer`](skills/ml-technical-reviewer/SKILL.md) | Revisión de consistencia, exposición de registros y limitaciones metodológicas | [Limitaciones del README](#limitaciones), [conclusiones y salidas agregadas del notebook](notebooks/01_data_exploration.ipynb) |

## Próximos pasos

- Incorporar nuevos lotes de datos y realizar validación temporal.
- Monitorear drift geográfico y cambios en la distribución de `priceRange`.
- Evaluar modelos ordinales específicos.
- Analizar representaciones textuales más controladas para `description`.
- Automatizar el entrenamiento y la inferencia mediante el orquestador batch definido en la arquitectura.
