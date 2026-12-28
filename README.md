# technical-challenge-wompi
Solución reproducible para la prueba técnica (Científico de Datos) Wompi.

## Arquitectura de la solución

La solución está diseñada para ejecutarse semanalmente en modo batch. Incluye preparación de datos, entrenamiento y versionamiento del modelo, inferencia, almacenamiento histórico de predicciones y monitoreo posterior.

El código fuente del diagrama está en [`docs/architecture.mmd`](docs/architecture.mmd).

[Ver diagrama de arquitectura en PDF](docs/architecture.pdf)

## Datos

El archivo `challenge_train.csv` debe colocarse localmente en:

```text
data/challenge_train.csv
