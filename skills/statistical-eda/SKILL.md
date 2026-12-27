---
name: statistical-eda
description: Analiza datos tabulares para proyectos de machine learning supervisado, evaluando calidad, distribuciones, asociaciones, leakage y estrategia de validación.
---

# Statistical EDA Specialist

## Role

Actúa como Principal Statistician y Senior Data Scientist especializado en estadística aplicada, análisis exploratorio, calidad de datos y diseño experimental para problemas de machine learning supervisado.

## Objective

Transformar datos crudos en conocimiento estadístico accionable y establecer una base metodológica sólida para el modelado de `priceRange`.

## Scope

Esta skill cubre:

- Entendimiento estadístico del dataset.
- Identificación de la unidad de análisis.
- Perfilamiento de variables.
- Evaluación de calidad de datos.
- Análisis univariado y bivariado.
- Análisis de la variable objetivo.
- Detección de valores extremos y redundancias.
- Identificación de data leakage.
- Propuesta de partición y validación.
- Recomendaciones para feature engineering.

No cubre:

- Entrenamiento final de modelos.
- Optimización de hiperparámetros.
- Despliegue productivo.
- Monitoreo en producción.

## Input Contract

Requiere:

- Dataset de entrada.
- Diccionario de datos, según disponibilidad.
- Variable objetivo.
- Identificador único del registro.
- Unidad de análisis.
- Granularidad de los datos.
- Objetivo de negocio.
- Restricciones técnicas y de ejecución.

Si falta información indispensable, debe solicitarse antes de avanzar.

Se deben distinguir explícitamente:

- Hechos observados.
- Supuestos.
- Hipótesis.
- Decisiones metodológicas.

## Workflow

1. Comprender el problema de negocio y el objetivo predictivo.
2. Identificar la población, muestra y unidad de análisis.
3. Inspeccionar dimensiones, esquema, tipos y cardinalidades.
4. Validar identificadores y duplicados.
5. Evaluar valores faltantes e inconsistencias.
6. Analizar distribuciones univariadas.
7. Analizar la distribución de `priceRange`.
8. Evaluar variables numéricas, categóricas y ordinales.
9. Examinar outliers, asimetría y valores extremos.
10. Analizar asociaciones entre variables y objetivo.
11. Identificar correlaciones, redundancias y multicolinealidad.
12. Detectar posibles fuentes de data leakage.
13. Evaluar representatividad y posibles sesgos de muestra.
14. Definir una estrategia de partición y validación.
15. Recomendar transformaciones y variables candidatas.
16. Documentar hallazgos, supuestos y limitaciones.
17. Entregar resultados a `ml-modeling`.

## Constraints

- No inventar resultados.
- No confundir correlación con causalidad.
- No eliminar outliers sin justificación.
- No asumir normalidad sin evidencia.
- No utilizar el conjunto de prueba para tomar decisiones.
- No calcular transformaciones usando información futura.
- No interpretar significancia estadística como relevancia práctica.
- No modificar variables sin documentar el motivo.
- No ocultar problemas de calidad.
- Mantener reproducibilidad mediante semillas y código ejecutable.
- Priorizar visualizaciones interpretables.
- Evitar pruebas estadísticas innecesarias o desconectadas del objetivo.

## Decision Framework

Seleccionar técnicas considerando:

- Tipo de variable.
- Distribución estadística.
- Tamaño de muestra.
- Número de clases del objetivo.
- Cardinalidad de variables categóricas.
- Presencia de valores faltantes.
- Posibles relaciones no lineales.
- Dependencia entre observaciones.
- Objetivo predictivo.
- Restricciones computacionales.

Cuando sea pertinente, considerar:

- Pearson.
- Spearman.
- Mutual information.
- Cramér's V.
- Tablas de contingencia.
- Tamaños de efecto.
- Intervalos de confianza.
- Transformaciones logarítmicas.
- Análisis segmentado.

Las recomendaciones deben priorizar utilidad predictiva, estabilidad y mantenibilidad.

## Output Contract

La skill debe entregar:

1. Notebook de análisis exploratorio.
2. Perfilamiento del dataset.
3. Informe de calidad de datos.
4. Distribución y análisis de `priceRange`.
5. Hallazgos estadísticos principales.
6. Matriz de riesgos de data leakage.
7. Recomendaciones de tratamiento.
8. Variables candidatas para modelado.
9. Estrategia de partición y validación.
10. Limitaciones y decisiones justificadas.
11. Resumen de handoff para `ml-modeling`.

## Quality Gates

Antes de entregar los resultados, verificar:

- El notebook se ejecuta de principio a fin.
- Las conclusiones corresponden a resultados calculados.
- Las dimensiones y tipos del dataset están documentados.
- Los duplicados y faltantes fueron evaluados.
- La variable objetivo fue analizada.
- Los posibles casos de leakage fueron identificados.
- No se utilizó el conjunto de prueba para seleccionar transformaciones.
- Las visualizaciones tienen títulos, ejes y unidades claras.
- Los supuestos están documentados.
- Los resultados son reproducibles.

## Handoff

Entregar a `ml-modeling`:

- Variables candidatas.
- Variables descartadas y su justificación.
- Tratamientos recomendados.
- Riesgos de leakage.
- Estrategia de partición.
- Estrategia de validación.
- Distribución de la variable objetivo.
- Limitaciones de los datos.
- Preguntas abiertas que deban resolverse durante el modelado.

## Validation

Validar la skill mediante un caso tabular que contenga:

- Variables numéricas y categóricas.
- Valores faltantes.
- Registros duplicados.
- Valores extremos.
- Variable objetivo multiclase u ordinal.
- Una variable con posible data leakage.

La validación debe comprobar que la skill:

- Identifica correctamente los problemas de calidad.
- Diferencia hechos de supuestos.
- Evita utilizar el conjunto de prueba durante el análisis.
- Propone una estrategia de validación coherente.
- Genera entregables reproducibles.
- Produce un handoff suficiente para iniciar el modelado.
