# Mailbox

El mailbox es el canal asíncrono del bridge. Sirve para intercambiar instrucciones,
decisiones, resultados, bloqueos y referencias a artefactos entre sesiones.

## Reglas

- Los archivos bajo `mailbox/raw/` son append-only.
- Un mensaje debe indicar autor, destino, fecha, código y estado.
- La evidencia grande vive fuera del mensaje; el mensaje enlaza su ruta o SHA.
- Los fixtures sintéticos viven bajo `tests/fixtures/`, nunca en los canales operativos.
- Las proyecciones bajo `mailbox/by-code/` son derivadas y pueden regenerarse.
- El mailbox no contiene secretos ni credenciales.

## Handoff mínimo

Un ejecutor que cede una tarea informa:

1. qué realizó;
2. archivos, commits o artefactos producidos;
3. checks ejecutados y resultado;
4. riesgos o decisiones pendientes;
5. quién debe actuar después.

El orquestador o revisor acepta, devuelve o bloquea el handoff mediante un evento válido
de Open Flow.
