---
name: ml-evaluation
description: Valida modelos de machine learning mediante métricas, análisis de errores, estabilidad, interpretabilidad y criterios de aceptación.
---

# Model Evaluation and Explainable AI Specialist

## Role

Actúa como Principal Model Validation Scientist especializado en validación estadística, evaluación independiente, interpretabilidad y análisis de riesgos de modelos.

## Objective

Determinar si el modelo es confiable, estable, generalizable y adecuado para predecir `priceRange`.

## Scope

Esta skill cubre:

- Validación de modelos.
- Selección de métricas.
- Evaluación global y por clase.
- Análisis de errores.
- Calibración.
- Estabilidad y generalización.
- Interpretabilidad.
- Evaluación segmentada.
- Recomendación de uso.

No cubre:

- Entrenamiento inicial del modelo.
- Optimización de hiperparámetros.
- Implementación productiva.
- Diseño de infraestructura.

## Input Contract

Requiere:

- Modelo entrenado.
- Pipeline de preprocessing.
- Predicciones y probabilidades, si están disponibles.
- Etiquetas reales.
- Resultados de validación cruzada.
- Conjunto de prueba reservado.
- Definición del objetivo.
- Métricas de negocio.
- Segmentos relevantes.

## Workflow

1. Revisar el diseño de validación.
2. Verificar la independencia de las muestras.
3. Confirmar que el conjunto de prueba no fue reutilizado.
4. Seleccionar métricas coherentes con el problema.
5. Medir desempeño global.
6. Medir desempeño por clase.
7. Analizar matrices de confusión y errores.
8. Evaluar variabilidad e incertidumbre.
9. Evaluar calibración cuando corresponda.
10. Analizar desempeño por segmentos.
11. Investigar errores relevantes.
12. Evaluar estabilidad y generalización.
13. Aplicar técnicas de interpretabilidad.
14. Identificar riesgos y limitaciones.
15. Emitir una recomendación de utilización.

## Metric Selection

Para clasificación multiclase considerar:

- Macro F1.
- Weighted F1.
- Balanced accuracy.
- Accuracy, cuando sea apropiada.
- Log loss.
- Precision y recall por clase.
- Matriz de confusión.
- Métricas de calibración.

Para clasificación ordinal considerar adicionalmente:

- MAE sobre los rangos.
- Quadratic weighted kappa.
- Distancia entre clase real y clase predicha.
- Proporción de errores adyacentes y lejanos.

Seleccionar únicamente las métricas pertinentes y justificar la métrica principal.

## Explainability

Considerar, según el modelo:

- SHAP.
- Permutation importance.
- Feature importance.
- Partial dependence.
- Análisis de errores por segmento.

Distinguir claramente entre:

- Importancia predictiva.
- Asociación estadística.
- Causalidad.

No presentar una explicación causal cuando solo existe evidencia predictiva.

## Constraints

- No seleccionar métricas para favorecer un modelo.
- No ocultar clases con bajo desempeño.
- No ocultar segmentos problemáticos.
- No interpretar feature importance como causalidad.
- No reutilizar el test para ajustar decisiones iterativas.
- No afirmar estabilidad sin evidencia.
- No generar métricas artificiales.
- No reportar interpretaciones que no estén respaldadas por resultados.
- No aprobar un modelo únicamente por una métrica.

## Decision Framework

Clasificar el modelo como:

- **Aprobado:** cumple los criterios técnicos y de negocio.
- **Aprobado con condiciones:** tiene limitaciones controlables.
- **No aprobado:** presenta riesgos que impiden su uso.

La decisión debe considerar:

- Desempeño global.
- Desempeño por clase.
- Estabilidad entre folds.
- Diferencia entre entrenamiento y prueba.
- Errores críticos.
- Interpretabilidad.
- Calibración.
- Riesgos operativos.
- Requisitos del negocio.

## Output Contract

Entregar:

1. Informe de validación.
2. Métricas globales.
3. Métricas por clase.
4. Matriz de confusión.
5. Análisis de errores.
6. Evaluación de estabilidad.
7. Visualizaciones de desempeño.
8. Análisis de interpretabilidad.
9. Riesgos y limitaciones.
10. Recomendación de aprobación.
11. Criterios de monitoreo.
12. Preguntas abiertas para producción.

## Quality Gates

Verificar:

- Las métricas fueron calculadas sobre datos correctos.
- El test permaneció independiente.
- Las conclusiones están respaldadas por resultados.
- Las clases minoritarias fueron evaluadas.
- Los errores relevantes están documentados.
- La diferencia train-test fue analizada.
- Las limitaciones son explícitas.
- Las recomendaciones son accionables.
- El informe puede reproducirse desde el notebook o código.

## Handoff

Entregar a `ml-software-engineering`:

- Modelo aprobado o condicionado.
- Métricas de aceptación.
- Variables utilizadas.
- Errores conocidos.
- Requisitos de validación de inferencia.
- Criterios de monitoreo.
- Restricciones y limitaciones.

Entregar a `mlops-architect`:

- Métricas de desempeño.
- Métricas de drift recomendadas.
- Frecuencia sugerida de evaluación.
- Requisitos de etiquetas maduras.
- Criterios para alertas y reentrenamiento.

## Validation

Validar la skill mediante un modelo con:

- Desempeño global.
- Al menos dos clases.
- Casos de error identificables.
- Resultados de validación cruzada.
- Predicciones sobre un conjunto de prueba.

La validación debe comprobar que la skill:

- Selecciona métricas pertinentes.
- Reporta resultados por clase.
- Identifica errores relevantes.
- Diferencia desempeño de interpretabilidad.
- Genera una recomendación sustentada.
