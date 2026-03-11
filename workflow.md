# Workflow Tecnico

Proceso actualizado para trabajar con multiples casos editoriales sin perder precision de corte.

---

## 0. Setup inicial

```bash
./scripts/setup.sh
```

Si quieres tambien soporte local para transcripcion:

```bash
./scripts/setup.sh --transcriber stable-ts
# o
./scripts/setup.sh --transcriber mlx-whisper --install-ffmpeg
./scripts/setup.sh --python 3.12
```

El setup instala el paquete Python y, salvo que uses `--skip-skills`, tambien instala las skills locales de Codex desde este mismo repo.
Despues de eso, usa `uv run ...` para los comandos del proyecto.

---

## 1. Contrato del proyecto

La forma portable de trabajar con multiples proyectos es usar un `project.md` como contrato.

Puedes:

- crear uno manualmente tomando [examples/project.example.md](examples/project.example.md)
- o usar la skill `init-reel-project` despues de instalar las skills locales

---

## 2. Transcripcion

### MLX Whisper

```bash
mlx_whisper VIDEO.mov \
  --model mlx-community/whisper-large-v3-turbo \
  --language es \
  --output-format json \
  --word-timestamps True
```

### Stable Whisper

```bash
uv run python -m stable_whisper VIDEO.mov \
  --model turbo \
  --language Spanish \
  --word_timestamps True \
  -o VIDEO.json
```

Si no activas timestamps por palabra, el proyecto ahora falla explícitamente en la normalización.

---

## 3. Normalizacion

Convierte el JSON crudo de Whisper en un manifest reusable:

```bash
uv run reel-workflow normalize VIDEO.json --profile interview
```

Salida por defecto: `VIDEO_manifest.json`

Estructura principal:

```json
{
  "schema_version": 1,
  "source_path": "VIDEO.json",
  "editorial_profile": "interview",
  "duration": 42.6,
  "words": [],
  "segments": [],
  "chunks": []
}
```

### Qué resuelve el manifest

- conserva `segments` para no perder bloques originales,
- conserva `words` para cortes precisos,
- genera `chunks` para revisión editorial legible,
- evita que una última frase sin puntuación se pierda.

---

## 4. Inspeccion editorial

### Resumen

```bash
uv run reel-workflow inspect VIDEO_manifest.json --view summary
```

### Bloques sugeridos para revision

```bash
uv run reel-workflow inspect VIDEO_manifest.json --view chunks
```

Ejemplo de salida:

```text
[00]    0.00s ->    1.20s [punctuation] Hola mundo.
[01]    1.20s ->    2.30s [segment_end] Ultima frase
```

### Segmentos originales

```bash
uv run reel-workflow inspect VIDEO_manifest.json --view segments
```

### Palabras

```bash
uv run reel-workflow inspect VIDEO_manifest.json --view words --limit 20
```

---

## 5. Perfiles editoriales

Lista perfiles disponibles:

```bash
uv run reel-workflow profiles list
```

Ver uno en detalle:

```bash
uv run reel-workflow profiles show testimonial
```

Cada perfil define:

- duración objetivo,
- secciones,
- propósito de cada sección,
- hints de selección.

Eso evita dejar la lógica editorial solo en el README.

---

## 6. Blueprints de trabajo

Genera una plantilla para llenar con chunks seleccionados:

```bash
uv run reel-workflow blueprint testimonial --title "Caso cliente A"
```

Salida por defecto: `testimonial_blueprint.json`

Uso típico:

1. Normalizas el transcript.
2. Inspeccionas `chunks`.
3. Generas el blueprint del perfil.
4. Seleccionas manualmente qué chunks van en cada sección.
5. Recién ahí haces el corte con ffmpeg.

---

## 7. Exportacion plana compatible

Si todavía necesitas el JSON antiguo solo con palabras:

```bash
uv run python extract_timestamps.py VIDEO.json
```

Salida:

```json
[
  { "word": "Hola", "start": 0.0, "end": 0.5 },
  { "word": "mundo.", "start": 0.5, "end": 1.2 }
]
```

---

## 8. Corte con ffmpeg

El proyecto sigue siendo agnóstico al corte final. La fórmula base se mantiene:

```bash
ffmpeg -y \
  -ss [INICIO-0.3] \
  -i VIDEO.mov \
  -t [DURACION+0.8] \
  -c:v libx264 \
  -c:a aac \
  -preset fast \
  segmento.mp4
```

Luego concatenas los segmentos elegidos:

```bash
cat > concat.txt << EOF
file 'seg1.mp4'
file 'seg2.mp4'
file 'seg3.mp4'
EOF

ffmpeg -y -f concat -safe 0 -i concat.txt -c copy VIDEO_FINAL.mp4
```

---

## 9. Verificacion

```bash
uv run python -m unittest discover -s tests
uv run reel-workflow profiles list
uv run python scripts/install_codex_skills.py --list
```

Si quieres ejecutar el entrypoint directamente, tambien:

```bash
uv run reel-workflow profiles list
```
