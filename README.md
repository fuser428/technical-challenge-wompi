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
├── data/
├── docs/
├── models/
├── notebooks/
├── reports/
├── src/
│   ├── features.py
│   └── predict.py
├── tests/
├── AGENTS.md
├── README.md
└── requirements.txt
```

## Entrenamiento

El entrenamiento y la evaluación se encuentran en:

```text
notebooks/01_data_exploration.ipynb
```

El notebook incluye:

- análisis exploratorio;
- validación de calidad de datos;
- benchmark de modelos;
- experimento TF-IDF;
- ingeniería de variables geográficas e inmobiliarias;
- optimización de XGBoost con Optuna;
- evaluación final;
- exportación del pipeline y sus metadatos.

Para abrir el notebook:

```bash
jupyter notebook notebooks/01_data_exploration.ipynb
```

Después de abrirlo, ejecuta las celdas en orden.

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