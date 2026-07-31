# GitHub Control Plane v0

Propuesta para controlar permisos de repositorios desde una aplicación sin convertirla
en un almacén de PATs ni conceder acceso implícito a todos los ejecutores.

## Perfiles

| Perfil | Lectura | Branch/worktree | PR | Push/merge a la rama protegida |
|---|---:|---:|---:|---:|
| `observer` | sí | no | no | no |
| `executor` | sí | sí, repos autorizados | crear o actualizar | no |
| `reviewer` | sí | no por defecto | comentar o aprobar según gate | no |
| `orchestrator` | sí | sí | crear o actualizar | sólo con autorización explícita |

El permiso efectivo es la intersección de rol, repositorio, operación, ruta y tarea.
Un botón de la interfaz no puede ampliar por sí solo ese permiso.

## GitHub CLI

- La aplicación invoca `gh` sin tokens en argumentos, URLs o logs.
- La autenticación se verifica con `gh auth status`.
- La identidad, host y scopes observados se muestran antes de habilitar acciones.
- El módulo comienza en modo lectura.
- La salida se redacta antes de entrar al bridge.

## Manifiesto por sesión

```json
{
  "profile": "executor",
  "repositories": ["owner/example-repository"],
  "operations": ["read", "branch", "pull-request"],
  "paths": ["src/", "tests/"],
  "expiresAt": "2026-08-01T18:00:00Z",
  "taskId": "BR-0001"
}
```

El manifiesto debe enlazar con `taskId`, `repoPath`, `baseSha`, `scope` y `writeLease`.
Push a ramas protegidas, merge y cambios de permisos quedan fuera del perfil ejecutor
inicial.

## Orden de implementación

1. `gh auth status` en modo lectura.
2. Lectura de repositorios y ramas autorizadas.
3. Creación de branch y worktree aislado.
4. Creación de PR y consulta de checks.
5. Push o merge sólo con un gate explícito del orquestador y del usuario.
