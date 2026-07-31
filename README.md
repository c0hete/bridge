# Bridge

Template genérico para coordinar un orquestador, ejecutores y revisores mediante un
mailbox append-only respaldado por Git.

Bridge transporta decisiones, contexto, handoffs y referencias a artefactos. No es un
repositorio de código de producto, no es un gestor de credenciales y no reemplaza las
políticas de integración del proyecto que lo utiliza.

## Principios

- El mailbox es un event log: los mensajes nuevos se agregan al final y no se reescribe
  el historial.
- Git aporta identidad, orden, diff y evidencia reproducible.
- Cada sesión trabaja en su propio clon o worktree.
- El orquestador coordina; los ejecutores implementan el alcance aprobado; los revisores
  validan la evidencia.
- Las credenciales viven fuera del repositorio, en el credential store o en un vault.

## Estructura

```text
mailbox/raw/       canales append-only
mailbox/by-code/   proyecciones derivadas, si el proyecto las necesita
docs/              contratos operativos
schemas/           esquemas versionados
scripts/           validadores deterministas
tests/             fixtures y pruebas
```

## Open Flow v0

El contrato experimental de coordinación está en [docs/OPEN-FLOW-V0.md](docs/OPEN-FLOW-V0.md).
Su snapshot requiere, como mínimo, `repoPath`, `baseSha`, `modelProfile` y `taskClass`.

Validación local:

```text
python scripts/validate_open_flow.py tests/fixtures/open-flow-v0.valid.json
python -m unittest tests/test_open_flow.py
```

## GitHub

La propuesta de control de permisos está en [docs/GITHUB-CONTROL-PLANE-V0.md](docs/GITHUB-CONTROL-PLANE-V0.md).
Comienza en modo lectura. Crear ramas, worktrees, PRs, pushes y merges son operaciones
separadas que requieren un gate explícito.

## Seguridad

No agregues tokens, cookies, contraseñas, claves privadas, archivos `.env` ni dumps de
credenciales. Nunca pongas un PAT en una URL, argumento visible, mensaje o commit.
