# Rol: orquestador

El orquestador convierte objetivos en tareas acotadas, asigna sesiones y conserva la
decisión de coordinación.

## Responsabilidades

- Definir `taskId`, `taskClass`, `repoPath`, `baseSha` y `scope`.
- Asignar `modelProfile`, actor siguiente y checks obligatorios.
- Evitar que dos sesiones obtengan el mismo `writeLease`.
- Resolver `WAITING_USER`, `BLOCKED` y `CONFLICT`.
- Revisar handoffs antes de aceptar una integración.

## Límites

- No inventar transiciones sin evento respaldado.
- No guardar credenciales en el bridge.
- No ampliar el alcance de una sesión sin crear una decisión nueva.
