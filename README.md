# unreal-claude-engine

Skill para que un agente de código (Claude Code u otro) **construya y renderice escenas en Unreal
Engine 5.8** sin tocar el editor: terreno generado, lago, cielo, bosque y pasto procedurales,
iluminación, y el cuadro final listo para un sitio web o una experiencia 2.5D.

Salió de un proyecto real: el exterior de un portafolio (un valle escondido con un bosque de
lluvias de oro alrededor de un lago), hecho de punta a punta por un agente hablando con el editor.
Todo lo que falló en el camino está documentado con su causa y su arreglo.

## Instalación en Claude Code

```bash
/plugin marketplace add luisxavierxd/unreal-claude-engine
/plugin install unreal-claude-engine
```

La skill se activa sola cuando le pides a Claude algo de Unreal: construir una escena, instalar
assets de Fab, sembrar follaje o renderizar. Antes del primer uso prepara el proyecto de Unreal
como dice `references/setup.md` (plugins, servidor MCP en el puerto 8100 y Python remoto).

Para otros agentes, o para leer y adaptar los scripts:

```bash
git clone https://github.com/luisxavierxd/unreal-claude-engine.git
```

Es una skill de **conocimiento**: su valor está en `SKILL.md`, `references/`, los scripts de
`scripts/` y la cadena completa de ejemplo en `examples/hidden-valley/`.

## Qué cubre

| Tema | Referencia |
|---|---|
| Proyecto, plugins, servidor MCP de Unreal, Python remoto, configuración | `references/setup.md` |
| Controlar el editor: toolsets MCP, idiomas de la API de Python, esperas | `references/editor-control.md` |
| Assets: Fab/Megascans por script, Poly Haven, HDRIs, recolorear | `references/assets-fab.md` |
| Terreno desde Blender, colisión, material de roca, agua, cielo, exposición | `references/scene.md` |
| Follaje: PCG, árboles Megaplants (Nanite), densidad, culling | `references/foliage.md` |
| Cuadro final: Movie Render Queue fuera del editor, HighResShot, profundidad, EXR | `references/rendering.md` |
| Síntoma → causa → arreglo | `references/troubleshooting.md` |

## Scripts

| Script | Para qué |
|---|---|
| `scripts/uepy.py` | Ejecutar Python dentro del editor abierto (remote execution) |
| `scripts/ue_mcp.py` | Cliente HTTP del servidor MCP de Unreal: toolsets, llamadas, captura del viewport |
| `scripts/fab.py` | Buscar e instalar contenido gratuito de Fab en el proyecto |
| `scripts/highres_shot.py` | Cuadro final desde el editor, por la cámara que elijas |
| `scripts/render.ps1` | Render con Movie Render Queue en un proceso aparte |
| `scripts/exr_preview.py` | Ver un EXR lineal con curva ACES |
| `scripts/wait_editor.sh` | Esperar a que el editor responda |

## Requisitos

Unreal Engine 5.8 (plugins ModelContextProtocol, PythonScriptPlugin, MovieRenderPipeline, PCG, Fab),
Python 3.10+ con `numpy`, `Pillow` y `OpenEXR` para los scripts externos, Blender 3.6+ para generar
terreno. Probado en Windows 10 con una RTX 3060 de 12 GB.

## Licencia

MIT (ver `LICENSE`). Los assets de terceros (Fab, Megascans, Poly Haven) no vienen en el repo y
conservan su propia licencia.
