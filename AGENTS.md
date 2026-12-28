# Instrucciones del proyecto

## Objetivo

Construir una solución reproducible de machine learning para predecir `priceRange`, incluyendo experimentación, código modular, artefacto del modelo, inferencia batch y arquitectura productiva.

## Uso de skills

Antes de ejecutar una tarea, identificar la skill correspondiente:

- `statistical-eda`: entendimiento, calidad y análisis exploratorio.
- `ml-modeling`: experimentación, comparación y selección de modelos.
- `ml-evaluation`: validación, métricas, errores e interpretabilidad.
- `ml-software-engineering`: industrialización, modularización y pruebas.
- `mlops-architect`: arquitectura, operación, monitoreo y reentrenamiento.
- `ml-technical-reviewer`: auditoría técnica y revisión final.

Consultar el archivo `SKILL.md` correspondiente antes de comenzar el procedimiento.

## Reglas generales

- No inventar resultados, métricas ni ejecuciones.
- Diferenciar hechos, supuestos, hipótesis y decisiones.
- Documentar las decisiones técnicas relevantes.
- Evitar data leakage en todas las etapas.
- No utilizar el conjunto de prueba para seleccionar modelos o transformaciones.
- Mantener consistencia entre entrenamiento e inferencia.
- Preferir soluciones simples, reproducibles y mantenibles.
- No incluir datos confidenciales, credenciales ni archivos `.env`.
- No modificar la arquitectura productiva documentada sin una justificación explícita.
- No afirmar que una prueba pasó sin ejecutarla.
- No agregar dependencias sin necesidad.

## Flujo de trabajo

1. Entender el requerimiento.
2. Identificar la skill aplicable.
3. Revisar las entradas y restricciones.
4. Ejecutar el procedimiento definido por la skill.
5. Validar los resultados.
6. Documentar hallazgos y decisiones.
7. Entregar el resultado a la siguiente skill mediante el handoff definido.
8. Registrar cambios con Git.

## Arquitectura

La arquitectura productiva oficial se encuentra en:

- `docs/architecture.mmd`
- `docs/architecture.pdf`

Las skills son una capa metodológica de desarrollo y no forman parte de los componentes productivos del diagrama.

## Control de cambios

Los cambios deben ser pequeños, revisables y descriptivos.

Usar mensajes de commit con esta estructura:

```text
tipo(ámbito): descripción breve
