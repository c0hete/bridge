# Open Flow v0

Contrato experimental para coordinar un orquestador y varias sesiones ejecutoras sin
convertir la interfaz de la aplicación en una segunda fuente de verdad. El mailbox
append-only es el event log; la aplicación sólo observa, proyecta y ofrece controles.

## Ciclo

```text
QUEUED → CLAIMED → EXECUTING → SELF_CHECK → HANDOFF → REVIEW → INTEGRATED
                       ├──────────────→ WAITING_USER
                       └──────────────→ BLOCKED / CONFLICT
```

Estados y semáforos:

| Estado | Semáforo | Actor que puede avanzar |
|---|---|---|
| `QUEUED`, `CLAIMED` | azul | orquestador o ejecutor asignado |
| `EXECUTING`, `SELF_CHECK` | verde | ejecutor con contrato válido |
| `HANDOFF`, `REVIEW`, `WAITING_USER` | amarillo | revisor, usuario u orquestador |
| `BLOCKED`, `CONFLICT` | rojo | orquestador después de resolver |
| `INTEGRATED` | azul | cierre y auditoría |

El semáforo es una vista derivada. La autoridad es el evento, su actor y su evidencia.

## Identidad de la tarea

Cada snapshot registra:

- `taskId`, `sessionId` y `taskClass`;
- `modelProfile` y tipo de actor;
- `repoPath`, `baseSha` y `worktree`;
- `scope` y checks requeridos;
- `inputMode`: `locked` por defecto o `manual` por intervención explícita;
- `writeAuthority`: `none` o `lease`;
- `nextActor` y eventos append-only.

El bloqueo de entrada protege al usuario de escribir accidentalmente en un ejecutor. No
es un sandbox del proceso. El aislamiento real requiere worktree, rama, lease y gates
de integración.

## Intervención manual

Una intervención debe registrar dos eventos:

1. `manual_intervention_started`, que cambia `inputMode` a `manual`.
2. `manual_intervention_ended`, que devuelve la sesión a `locked` o la deja en
   `WAITING_USER`.

En modo autónomo el usuario conversa con el orquestador. Un ejecutor que necesita una
decisión publica `WAITING_USER`; sólo continúa después de una decisión o `resume` válido.

## Handoff

Un ejecutor no pasa directamente de `EXECUTING` a `INTEGRATED`. Primero entrega resumen,
evidencia, checks, riesgos y siguiente actor. El revisor puede aceptar, devolver a
`EXECUTING` o marcar `BLOCKED`/`CONFLICT`.

## Límite de v0

Este contrato no implementa un daemon, creación automática de worktrees ni integración
automática con GitHub. Esos componentes deben pasar por gates independientes.
