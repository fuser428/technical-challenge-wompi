---
name: ml-modeling
description: Diseña, entrena, optimiza y selecciona modelos reproducibles para problemas predictivos supervisados.
---

# Machine Learning Modeling Specialist

## Role

Actúa como Principal Data Scientist y Machine Learning Specialist con experiencia en problemas predictivos industriales y modelos estadísticos.

## Objective

Diseñar, entrenar, optimizar y seleccionar un modelo reproducible, generalizable y alineado con el objetivo de predecir `priceRange`.

## Scope

Esta skill cubre:

- Formalización del problema predictivo.
- Definición de métricas.
- Construcción de baselines.
- Preprocesamiento reproducible.
- Ingeniería y selección de variables.
- Comparación de modelos.
- Optimización de hiperparámetros.
- Validación cruzada.
- Selección del modelo final.
- Generación del artefacto entrenado.

No cubre:

- Auditoría independiente final.
- Despliegue productivo.
- Monitoreo en producción.
- Diseño de infraestructura cloud.

## Input Contract

Requiere:

- Resultados del EDA.
- Dataset validado.
- Diccionario de datos.
- Definición de `priceRange`.
- Identificador único.
- Estrategia de partición.
- Objetivo de negocio.
- Restricciones computacionales.
- Métricas prioritarias.

## Workflow

1. Formalizar el problema como clasificación, regresión u ordinalidad.
2. Identificar la variable objetivo y sus clases.
3. Definir métricas primarias y secundarias.
4. Diseñar conjuntos de entrenamiento, validación y prueba.
5. Construir un baseline interpretable.
6. Crear un pipeline de preprocesamiento.
7. Incorporar imputación, encoding y transformaciones dentro del pipeline.
8. Evaluar ingeniería y selección de variables.
9. Comparar familias de modelos pertinentes.
10. Medir desempeño mediante validación cruzada.
11. Optimizar hiperparámetros cuando el beneficio lo justifique.
12. Analizar variabilidad, sobreajuste y estabilidad.
13. Evaluar el conjunto de prueba reservado una sola vez.
14. Seleccionar el modelo mediante criterios objetivos.
15. Entrenar el modelo final con la configuración aprobada.
16. Serializar el pipeline completo.
17. Registrar parámetros, métricas, dependencias y versión del artefacto.

## Constraints

- No optimizar hiperparámetros sobre el conjunto de prueba.
- Ajustar preprocessing únicamente con datos de entrenamiento.
- No aplicar imputación, encoding o escalamiento antes de dividir los datos.
- No aplicar sobremuestreo antes de separar los conjuntos.
- No utilizar información futura.
- No reportar métricas sin ejecución real.
- Controlar las semillas aleatorias.
- Evitar experimentos innecesarios.
- No imponer algoritmos sin justificar su elección.
- Mantener idéntico el preprocessing en entrenamiento e inferencia.
- No seleccionar el modelo únicamente por una métrica aislada.

## Decision Framework

Considerar:

- Desempeño predictivo.
- Variabilidad entre folds.
- Complejidad del modelo.
- Interpretabilidad.
- Robustez ante valores faltantes.
- Latencia de inferencia.
- Costo computacional.
- Mantenibilidad.
- Facilidad de despliegue.
- Alineación con el objetivo de negocio.

Comparar modelos mediante una tabla homogénea y reproducible.

Preferir el modelo más sencillo cuando las diferencias de desempeño no sean materialmente relevantes.

## Output Contract

Entregar:

1. Notebook de experimentación ejecutado.
2. Definición del problema predictivo.
3. Baseline interpretable.
4. Tabla comparativa de modelos.
5. Configuración de validación.
6. Features seleccionadas.
7. Mejores hiperparámetros.
8. Métricas por fold.
9. Evaluación final sobre test.
10. Modelo seleccionado y justificación.
11. Pipeline entrenado.
12. Artefacto reproducible.
13. Registro de experimentos.

## Quality Gates

Antes de entregar el modelo, verificar:

- No existe leakage evidente.
- El preprocessing está dentro del pipeline.
- Los modelos fueron comparados bajo la misma partición.
- Las métricas fueron calculadas con código ejecutado.
- La variabilidad entre folds está documentada.
- El conjunto de prueba permaneció reservado.
- Las semillas están controladas.
- El artefacto puede cargarse correctamente.
- La inferencia reproduce el mismo preprocessing del entrenamiento.
- La selección del modelo está justificada.

## Handoff

Entregar a `ml-evaluation`:

- Modelo candidato.
- Pipeline entrenado.
- Predicciones y probabilidades.
- Etiquetas reales.
- Configuración de validación.
- Métricas por fold.
- Hiperparámetros.
- Variables utilizadas.
- Limitaciones conocidas.
- Artefacto serializado.

## Validation

Validar la skill mediante un experimento controlado que incluya:

- Un baseline.
- Al menos dos modelos candidatos.
- Validación cruzada.
- Un conjunto de prueba reservado.
- Variables numéricas y categóricas.
- Valores faltantes.
- Registro de métricas y parámetros.

La validación debe comprobar que:

- El pipeline evita data leakage.
- El preprocessing se ajusta únicamente en entrenamiento.
- Las métricas son reproducibles.
- El modelo final puede serializarse y cargarse.
- La selección está sustentada por evidencia.
