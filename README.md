# Reel Workflow

Herramientas para transcribir videos con timestamps palabra por palabra y generar cortes precisos con ffmpeg.

## Requisitos

```bash
# Transcripción (elegir una)
brew install uv && uv tool install mlx-whisper  # Recomendado para Mac Apple Silicon
# o
pip install stable-ts                            # Alternativa CPU

# Edición de video
brew install ffmpeg
```

## Uso Rápido

### 1. Transcribir con timestamps por palabra

```bash
mlx_whisper VIDEO.mov --model mlx-community/whisper-large-v3-turbo --language es --output-format json --word-timestamps True
```

### 2. Limpiar a JSON solo con palabras

```bash
python3 extract_timestamps.py VIDEO.json
```

Genera `VIDEO_words.json`:
```json
[
  {"word": "Hola", "start": 0.0, "end": 0.5},
  {"word": "mundo", "start": 0.5, "end": 1.0}
]
```

### 3. Cortar segmentos con ffmpeg

```bash
# Extraer segmento (con buffer -0.3s antes, +0.5s después)
ffmpeg -y -ss [INICIO-0.3] -i VIDEO.mov -t [DURACION+0.8] -c:v libx264 -c:a aac -preset fast segmento.mp4
```

### 4. Concatenar segmentos

```bash
cat > concat.txt << EOF
file 'seg1.mp4'
file 'seg2.mp4'
file 'seg3.mp4'
EOF

ffmpeg -y -f concat -safe 0 -i concat.txt -c copy VIDEO_FINAL.mp4
```

## Documentación

- **[workflow.md](workflow.md)** - Proceso técnico detallado paso a paso

## Línea Editorial

Este toolkit es agnóstico respecto al contenido. La selección de qué partes usar depende de tu línea editorial:

- **Reels testimoniales**: Hook emotivo → Contexto → Acción → Cierre
- **Tutoriales**: Intro → Pasos → Resultado
- **Entrevistas**: Mejores frases → Orden narrativo
- **Promocionales**: CTA → Beneficios → CTA

El JSON con timestamps por palabra te permite cortar con precisión milimétrica para cualquier formato.
