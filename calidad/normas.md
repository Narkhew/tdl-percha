# Antecedentes normativos: de ISO/IEC 9126 a SQuaRE, e ISO 9001 (E2)

## Cómo se relacionan

| Norma | Qué es | Qué pasó con ella | Qué usa Percha |
|---|---|---|---|
| ISO/IEC 9126 (partes 1 a 4, 2001–2004) | Modelo de calidad del producto de software: 6 características (funcionalidad, fiabilidad, usabilidad, eficiencia, mantenibilidad, portabilidad) y un modelo de calidad en uso; las partes 2 a 4 traían métricas | Fue reemplazada por la familia ISO/IEC 25000 (SQuaRE). Ya no está vigente | Solo como antecedente del temario |
| ISO/IEC 14598 | Proceso para evaluar un producto de software | Reemplazada por ISO/IEC 25040 (proceso de evaluación) | La evaluación de `calidad/iso25010.md` sigue la idea de 25040: definir metas, medir, calificar |
| ISO/IEC 25000 (SQuaRE) | Familia "Systems and software Quality Requirements and Evaluation": une modelo, medición, requisitos y evaluación | Vigente. Divisiones: 2500n gestión, 2501n modelo, 2502n medición, 2503n requisitos, 2504n evaluación | Marco general |
| ISO/IEC 25010 | Modelo de calidad del producto. La versión de 2011 pasó de 6 a 8 características al separar seguridad y compatibilidad; la de 2023 tiene 9 (agrega protección) y renombra usabilidad como capacidad de interacción y portabilidad como flexibilidad | Sucesora directa de 9126-1 | `calidad/iso25010.md` |
| ISO/IEC 25012 | Modelo de calidad de los datos: 15 características, inherentes (exactitud, completitud, consistencia, credibilidad, actualidad) y dependientes del sistema (disponibilidad, portabilidad, recuperabilidad), más las que son de ambos tipos | No tenía equivalente en 9126 | `calidad/iso25012.md` |
| ISO/IEC 25023 y 25024 | Medición de la calidad del producto (25023) y de los datos (25024) | Reemplazan las métricas de 9126-2 y 9126-3 | Las fórmulas de las tablas de 25010 y 25012 |
| ISO 9001:2015 | Sistema de gestión de la calidad de cualquier organización, con enfoque a procesos, ciclo PHVA (planificar, hacer, verificar, actuar) y pensamiento basado en riesgos | Vigente (con una enmienda de 2024 sobre cambio climático) | El plan SQA y la puerta de calidad siguen el ciclo PHVA |

## Diferencia clave

ISO/IEC 9126 y SQuaRE evalúan **el producto** (el software y sus datos). ISO 9001 evalúa **el proceso y la organización**
que lo produce: no dice cómo debe ser un software, sino cómo se gestiona el trabajo para que salga bien de forma repetible.

## El enfoque a procesos de ISO 9001 en Percha

| Etapa del ciclo PHVA | En Percha |
|---|---|
| Planificar | `calidad/objetivos.md` (metas medibles) y `calidad/plan_sqa.md` |
| Hacer | Captura programada, pipeline bronce → plata → oro |
| Verificar | Puerta de calidad, `calidad/fiabilidad.md`, pruebas en la integración continua, auditoría cruzada |
| Actuar | Registro de defectos con acción correctiva (`calidad/defectos-*.csv`) y cierre de los hallazgos de la auditoría en E3 |
