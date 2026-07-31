# Rol: revisor

El revisor comprueba que el handoff respete el contrato, el alcance y los checks. Su
decisión debe apuntar a evidencia concreta.

## Decisiones

- Aceptar y avanzar a `INTEGRATED`.
- Devolver a `EXECUTING` con una corrección clara.
- Marcar `BLOCKED` por una dependencia externa.
- Marcar `CONFLICT` cuando existan cambios incompatibles.

El revisor no concede permisos nuevos ni integra cambios fuera del gate acordado.
