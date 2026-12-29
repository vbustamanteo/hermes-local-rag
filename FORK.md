# Fork: hermes-local-rag con soporte multiplataforma (Linux + Windows)

Fork personal del plugin **hermes-local-rag 1.6.1** creado el 2026-12-28.
Mantiene intacto el comportamiento original en Linux/macOS (daemon de inferencia
POSIX con fcntl) y agrega soporte Windows mediante un embedder in-process.

## Ramas

| Rama | Contenido |
|---|---|
| `main` | Upstream 1.6.1 **prístino** (del tarball oficial, sin parches) |
| `cross-platform` | Estado multiplataforma **parcheado y verificado** |
| Tag `v1.6.1-crossplatform` | Instantánea verificada del estado parcheado |

## El parche (rama cross-platform)

El parche de código (solo `local_rag/`, sin los documentos del fork) son 9 archivos, +117/−15 líneas: `git diff main cross-platform -- local_rag`.

- **Nuevo** `local_rag/win_embedder.py`: `WindowsInProcessEmbedder`
  (LiteRT/CLIP in-process, misma interfaz + truncación/normalización que el
  `ModelBackend` del daemon).
- **Ramas `sys.platform == "win32"`** (con `else` que conserva el camino
  POSIX original `InferenceClient`): `provider.py`, `cli.py`, `backfill.py`,
  `embedder.py`, `visual.py`, `dashboard/plugin_api.py`.
- **Guards** `getattr(os, 'O_NOFOLLOW', 0)` / `hasattr(os, 'fchmod')` en
  `images.py` (en Linux los atributos existen → comportamiento idéntico).
- `plugin.yaml` (metadatos).

En Linux nada cambia: `inference.py` (fcntl) está intacto, el lock usa
`fcntl.flock` (las ramas `msvcrt` de `database.py` son código upstream), y
`win_embedder.py` nunca se importa fuera de las ramas win32.

## Restaurar tras un `hermes pm update` que revierte los parches

```bash
./restore-cross-platform.sh
```

Copia los 9 archivos parcheados a `%LOCALAPPDATA%\hermes\plugins\local_rag\`
y avisa del paso crítico: **reiniciar el gateway de Hermes**, porque el gateway
cachea los módulos de plugins en `sys.modules` (un parche no toma efecto en
sesiones del mismo gateway en ejecución).

ADVERTENCIA: el script restaura el parche **para la versión 1.6.1**. Si el
update instala una versión nueva (1.7+), no lo ejecutes a ciegas: revisa
`git diff main cross-platform` y reaplica el parche módulo por módulo sobre
la nueva base.

## Publicar en GitHub (opcional)

```bash
git remote add origin https://github.com/<tu-usuario>/hermes-local-rag.git
git push -u origin main cross-platform --tags
```
