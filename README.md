# Bridge

> **In English:** Bridge is a Git-backed coordination layer for teams of AI coding agents. An
> orchestrator splits the work into scoped tasks, executors (Claude, Codex or any other agent)
> implement them in their own clone or worktree, and reviewers check the evidence before anything
> is integrated. Every request, decision and handoff is an append-only message in Git, so the whole
> process is auditable. Permissions follow least privilege: an agent only gets the repositories,
> operations and paths its task needs, and writing requires an explicit lease. The documentation
> below is in Spanish.

Capa de coordinación para equipos de agentes de IA que trabajan sobre un mismo proyecto,
respaldada por Git. Un orquestador reparte el trabajo en tareas acotadas, los ejecutores lo
implementan y los revisores validan la evidencia antes de integrar.

Bridge transporta decisiones, contexto, handoffs y referencias a artefactos. No es un
repositorio de código de producto, no es un gestor de credenciales y no reemplaza las
políticas de integración del proyecto que lo utiliza.

## Qué problema resuelve

Cuando varias sesiones de agentes trabajan en paralelo, el chat deja de servir como fuente de
verdad: el contexto se pierde entre sesiones, los agentes se esperan entre sí y nadie puede
reconstruir quién decidió qué. Bridge saca la coordinación del chat y la pone en Git, que ya
aporta identidad, orden, diff y evidencia reproducible.

## Cómo funciona

```mermaid
flowchart LR
    U[Usuario] <--> O[Orquestador]
    O -- "to-executors.md" --> E1[Ejecutor A<br/>worktree propio]
    O -- "to-executors.md" --> E2[Ejecutor B<br/>worktree propio]
    E1 -- "to-orchestrator.md" --> O
    E2 -- "to-orchestrator.md" --> O
    E1 -. handoff .-> R[Revisor]
    E2 -. handoff .-> R
    R -- "acepta / devuelve / bloquea" --> O
```

- **Comunicación en estrella:** hay dos canales, uno hacia el orquestador y otro hacia los
  ejecutores. Un ejecutor no le pide nada a otro ejecutor: escala al orquestador, que decide.
  Así no hay sesiones esperándose entre sí ni estado repartido.
- **Mailbox append-only:** cada mensaje se agrega al final del canal y nunca se reescribe.
  Una corrección es un mensaje nuevo que referencia al anterior.
- **Una sesión, un clon o worktree:** nadie escribe en el directorio de otra sesión.

## Ciclo de una tarea (Open Flow v0)

```mermaid
stateDiagram-v2
    [*] --> QUEUED
    QUEUED --> CLAIMED
    CLAIMED --> EXECUTING
    EXECUTING --> SELF_CHECK
    SELF_CHECK --> HANDOFF
    HANDOFF --> REVIEW
    REVIEW --> INTEGRATED
    REVIEW --> EXECUTING: devuelto
    EXECUTING --> WAITING_USER
    EXECUTING --> BLOCKED
    EXECUTING --> CONFLICT
    INTEGRATED --> [*]
```

Un ejecutor nunca pasa directo de `EXECUTING` a `INTEGRATED`: entrega resumen, evidencia,
checks, riesgos y siguiente actor, y un revisor decide. Si necesita una decisión humana publica
`WAITING_USER` y espera. El contrato completo está en [docs/OPEN-FLOW-V0.md](docs/OPEN-FLOW-V0.md)
y el validador comprueba sus invariantes: transiciones permitidas, `baseSha` válido, que el lease
sea de la sesión que escribe y que el snapshot no contenga tokens.

## Seguridad por diseño

- **Mínimo privilegio:** el permiso efectivo de una sesión es la intersección de rol,
  repositorio, operación, ruta y tarea, con fecha de expiración. Todo empieza en solo lectura;
  push y merge a ramas protegidas quedan fuera del perfil ejecutor
  ([docs/GITHUB-CONTROL-PLANE-V0.md](docs/GITHUB-CONTROL-PLANE-V0.md)).
- **Escritura con lease:** para escribir, una sesión necesita un `writeLease` a su nombre, y dos
  sesiones no pueden tener el mismo.
- **Decisiones explícitas y registradas:** intervenir una sesión a mano, ampliar un alcance o
  integrar cambios queda como evento o decisión en el mailbox, nunca como un acuerdo en el chat.
- **Sin secretos en el bridge:** credenciales en el credential store o en un vault, nunca en
  mensajes, URLs ni commits. La salida de las herramientas se redacta antes de entrar al mailbox.

## Origen y lecciones

Este template se extrajo de un bridge privado que coordinó durante tres meses de 2026 a un
orquestador y varias sesiones ejecutoras especializadas (servidor, launcher, portal, rendimiento,
entre otras) con agentes de distintos proveedores, en SoulForge, un proyecto propio de
preservación y estudio. Algunas reglas de este contrato salen directamente de esa operación:

- **Estrella en vez de malla:** cuando los ejecutores se pedían cosas entre sí aparecían esperas
  cruzadas y bloqueos. Centralizar en el orquestador los eliminó.
- **Commit y push en el mismo ciclo:** un commit local sin publicar dejaba a las demás sesiones
  trabajando sobre un estado viejo y trababa su sincronización.
- **Vigilar el resultado, no solo la recepción:** un token revocado dejó de actualizar el estado
  consolidado mientras el webhook seguía respondiendo bien. Desde entonces se monitorea el
  resultado de cada procesamiento.
- **El límite de confianza es un permiso, no un texto:** el estado consolidado vive en un
  repositorio aparte que los ejecutores no pueden escribir; no se confía en encabezados ni en
  nombres declarados en los mensajes.

## Estructura

```text
mailbox/raw/       canales append-only
mailbox/by-code/   proyecciones derivadas, si el proyecto las necesita
roles/             orquestador, ejecutor y revisor
docs/              contratos operativos (Open Flow, control de permisos en GitHub)
schemas/           esquemas versionados
scripts/           validadores deterministas
tests/             fixtures sintéticos y pruebas
```

## Empezar

1. Crea tu bridge a partir de este repositorio (fork o copia, idealmente privado) y agrega los
   canales `mailbox/raw/to-orchestrator.md` y `mailbox/raw/to-executors.md`.
2. Lee [CONVENCION-PUENTE.md](CONVENCION-PUENTE.md) (formato de mensajes y reglas de Git) y el rol
   que corresponde a cada sesión en [roles/](roles/).
3. Valida los snapshots de Open Flow:

```text
python scripts/validate_open_flow.py tests/fixtures/open-flow-v0.valid.json
python -m unittest tests/test_open_flow.py
```

## Límites de la v0

No incluye un daemon, creación automática de worktrees ni integración automática con GitHub.
Esos componentes deben pasar por gates independientes. El bloqueo de entrada de una sesión
protege de escrituras accidentales, pero no es un sandbox del proceso: el aislamiento real
requiere worktree, rama, lease y gates de integración.
