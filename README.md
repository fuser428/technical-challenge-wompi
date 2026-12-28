# technical-challenge-wompi

Solución reproducible para la prueba técnica de Científico de Datos de Wompi.

## Arquitectura de la solución

La solución está diseñada para ejecutarse semanalmente en modo batch. Incluye preparación de datos, entrenamiento y versionamiento del modelo, inferencia, almacenamiento histórico de predicciones y monitoreo posterior.

El código fuente del diagrama está en [docs/architecture.mmd](docs/architecture.mmd).

[Ver diagrama de arquitectura en PDF](docs/architecture.pdf)

## Datos

El archivo `challenge_train.csv` debe colocarse localmente en:

```text
data/challenge_train.csv
```

## Entorno y dependencias

Se recomienda utilizar Python 3.12 o superior.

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
  --output-dir reports/generated/retrained_model
```

Los hiperparámetros seleccionados mediante Optuna se encuentran versionados en [configs/model_config.json](configs/model_config.json).

El entrenamiento utiliza una separación estratificada 80/20 y una semilla fija de 42.

Se verificó que el modelo reentrenado reproduce las métricas, las predicciones y las probabilidades del modelo aprobado.

El directorio de salida debe estar libre de artefactos previos para evitar sobrescrituras accidentales.

### Experimentación

El análisis exploratorio, el benchmark de modelos, la ingeniería de variables y la optimización con Optuna están documentados en:

[Notebook de análisis y modelado](notebooks/01_data_exploration.ipynb)

Para abrirlo:

```bash
jupyter notebook notebooks/01_data_exploration.ipynb
```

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

## Inferencia

Para generar predicciones sobre un archivo CSV:

```bash
python src/predict.py \
  --input data/challenge_train.csv \
  --output predictions/sample_predictions.csv
```

También se puede especificar un modelo diferente:

```bash
python src/predict.py \
  --input ruta/entrada.csv \
  --output ruta/predicciones.csv \
  --model models/price_range_xgboost_pipeline.joblib
```

### Entrada

El archivo de entrada debe contener las siguientes variables:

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
- probabilidad estimada para cada rango de precio.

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

El proyecto incorpora 17 pruebas automatizadas mediante `unittest`, distribuidas de la siguiente manera:

| Componente | Pruebas |
|---|---:|
| Ingeniería de variables | 5 |
| Inferencia | 6 |
| Entrenamiento | 6 |
| **Total** | **17** |

Las pruebas comprueban:

- Cálculo correcto de las variables derivadas.
- Conservación de las referencias geográficas durante la inferencia.
- Validación del esquema de entrada.
- Manejo de denominadores iguales a cero.
- Generación de predicciones y probabilidades válidas.
- Conservación del identificador `uid`.
- Entrenamiento y serialización del pipeline.

Para ejecutar todas las pruebas:

```bash
python -m unittest discover -s tests -v
```

Las pruebas utilizan datos sintéticos y no requieren el dataset original.

Resultado de la validación local: **17 de 17 pruebas exitosas**.

## Limitaciones

- El dataset contiene aproximadamente diez mil registros.
- El objetivo corresponde a rangos discretos y no a un precio continuo.
- La variable `description` no se incorporó al modelo final porque el experimento TF-IDF presentó menor desempeño.
- Las coordenadas geográficas pueden perder capacidad predictiva si cambia la distribución territorial de los inmuebles.
- No se realizó una validación temporal porque el dataset no contiene una fecha de corte adecuada.
- La clase `350000-450000` presenta mayor dificultad de separación.

## Declaración de uso de inteligencia artificial

Se utilizó asistencia de inteligencia artificial durante el desarrollo, siguiendo las skills versionadas dentro del repositorio:

- `statistical-eda`;
- `ml-modeling`;
- `ml-evaluation`;
- `ml-software-engineering`;
- `mlops-architect`;
- `ml-technical-reviewer`.

Estas skills guiaron el análisis exploratorio, la selección y evaluación de modelos, la ingeniería de variables, la organización del código, la definición de la arquitectura y la revisión técnica del notebook.

La inteligencia artificial se utilizó como apoyo para estructurar el proyecto, proponer alternativas metodológicas, revisar código y mejorar la documentación. Todas las decisiones finales, ejecuciones, métricas y validaciones fueron realizadas y verificadas en el entorno local del proyecto.

## Próximos pasos

- Incorporar nuevos lotes de datos y realizar validación temporal.
- Monitorear drift geográfico y cambios en la distribución de `priceRange`.
- Evaluar modelos ordinales específicos.
- Analizar representaciones textuales más controladas para `description`.
- Automatizar el entrenamiento y la inferencia mediante el orquestador batch definido en la arquitectura.