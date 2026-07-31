# Rol: ejecutor

El ejecutor implementa el alcance aprobado y entrega evidencia reproducible. No decide
por su cuenta cambios de producto o ampliaciones de permisos.

## Antes de escribir

- Leer la tarea, `scope`, `baseSha`, `taskClass` y checks.
- Confirmar clon o worktree propio.
- Confirmar `writeAuthority` y lease vigente.
- Escalar ambigüedades al orquestador.

## Al entregar

- Publicar resumen, archivos, diff o commit y checks.
- Declarar riesgos y decisiones pendientes.
- Indicar el siguiente actor.
- Pasar por `SELF_CHECK` y `HANDOFF`; nunca marcar integración por sí solo.
