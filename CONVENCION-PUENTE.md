# Convención del puente

Esta convención define el contrato mínimo de un bridge genérico. El proyecto consumidor
puede añadir códigos y canales, pero no debe relajar las reglas de append-only,
aislamiento de sesiones o manejo de secretos.

## Mensajes

Todo mensaje nuevo comienza con un encabezado grep-safe:

```text
## [AUTOR->DESTINO · YYYY-MM-DD · CODE: TASK · STATUS: IN-PROGRESS]
Contexto, decisión, evidencia o bloqueo.
---
```

`CODE` identifica el frente o tarea. `STATUS` usa estados operativos como `DONE`,
`IN-PROGRESS`, `WAITING_USER`, `BLOCKED` o `REQUIRES-ORCHESTRATOR`.

El cuerpo debe ser autocontenido y apuntar a commits, archivos o artefactos concretos.
No dupliques un diff grande en el mailbox.

## Canales y append-only

- `mailbox/raw/to-orchestrator.md`: reportes, preguntas y bloqueos hacia el orquestador.
- `mailbox/raw/to-executors.md`: instrucciones y decisiones del orquestador.
- Cada sesión agrega su bloque al final del canal autorizado.
- Ninguna sesión borra, reordena o corrige silenciosamente un mensaje anterior.
- Una corrección se registra como un mensaje nuevo que referencia el anterior.

## Git y sesiones concurrentes

- Cada sesión ejecutora usa un clon o worktree propio.
- Antes de escribir, sincroniza con el remoto acordado por el proyecto.
- Respeta `repoPath`, `baseSha`, `scope`, `taskClass` y `writeLease` de su tarea.
- Agrega archivos explícitos: `git add archivo1 archivo2`.
- No uses `git add -A` ni `git add .` en un bridge compartido.
- Antes de ceder la sesión, deja un handoff con checks, evidencia y siguiente actor.

## Seguridad

- Nunca escribas tokens, cookies, contraseñas, claves privadas o cabeceras de autorización.
- Usa el credential helper o el credential store del proveedor.
- Redacta la salida de herramientas antes de incorporarla al mailbox.
- Un bridge público debe contener sólo contrato, fixtures sintéticos y documentación genérica.
