# Workflow Técnico

Proceso detallado para transcribir videos y generar cortes precisos.

---

## 1. Transcripción

### MLX Whisper (Recomendado - Mac Apple Silicon)

```bash
mlx_whisper VIDEO.mov \
  --model mlx-community/whisper-large-v3-turbo \
  --language es \
  --output-format json \
  --word-timestamps True
```

**Velocidad aproximada**: 2-3x tiempo real (video de 5 min ≈ 2 min de proceso)

### Stable Whisper (Alternativa CPU)

```bash
python3 -m stable_whisper VIDEO.mov \
  --model turbo \
  --language Spanish \
  -o VIDEO.json
```

**Nota**: Agregar `--word-timestamps` si se requiere precisión por palabra.

---

## 2. Estructura del JSON de Whisper

El JSON generado contiene metadata innecesaria para edición:

```json
{
  "text": "Texto completo...",
  "segments": [
    {
      "id": 0,
      "start": 0.0,
      "end": 2.5,
      "text": "Hola mundo",
      "tokens": [50383, 18840],
      "temperature": 0,
      "avg_logprob": -0.17,
      "compression_ratio": 1.5,
      "no_speech_prob": 0.0001,
      "words": [
        {"word": "Hola", "start": 0.0, "end": 0.5, "probability": 0.99},
        {"word": "mundo", "start": 0.5, "end": 1.0, "probability": 0.98}
      ]
    }
  ]
}
```

---

## 3. Limpieza del JSON

### Usando el script incluido

```bash
python3 extract_timestamps.py VIDEO.json
```

Genera `VIDEO_words.json` con solo lo necesario:

```json
[
  {"word": "Hola", "start": 0.0, "end": 0.5},
  {"word": "mundo", "start": 0.5, "end": 1.0}
]
```

### Script manual (una línea)

```bash
python3 -c "
import json
with open('VIDEO.json') as f: data = json.load(f)
words = [{'word': w['word'].strip(), 'start': w['start'], 'end': w['end']}
         for seg in data['segments'] for w in seg.get('words', [])]
json.dump(words, open('VIDEO_words.json', 'w'), ensure_ascii=False, indent=2)
print(f'{len(words)} palabras extraídas')
"
```

---

## 4. Análisis del contenido

Con el JSON limpio, identificar las frases a usar según tu línea editorial.

### Ejemplo: Ver transcripción formateada

```bash
python3 -c "
import json
with open('VIDEO_words.json') as f: words = json.load(f)
line = []
for w in words:
    line.append(w['word'])
    if w['word'].endswith(('.', '?', '!')):
        print(f\"{line[0]}... | {words[words.index(w)-len(line)+1]['start']:.1f}s - {w['end']:.1f}s\")
        line = []
"
```

---

## 5. Extracción de segmentos con ffmpeg

### Fórmula de buffer

Para evitar cortar palabras:
- **Inicio**: timestamp - 0.3s
- **Duración**: (end - start) + 0.8s

### Comando base

```bash
ffmpeg -y \
  -ss [INICIO] \
  -i VIDEO.mov \
  -t [DURACION] \
  -c:v libx264 \
  -c:a aac \
  -preset fast \
  segmento.mp4
```

### Ejemplo práctico

Si quieres extraer desde 19.58s hasta 22.82s:

```bash
# Cálculo:
# Inicio: 19.58 - 0.3 = 19.28
# Duración: (22.82 - 19.58) + 0.8 = 4.04

ffmpeg -y -ss 19.28 -i VIDEO.mov -t 4.04 -c:v libx264 -c:a aac -preset fast seg1.mp4
```

---

## 6. Concatenación

### Crear archivo de lista

```bash
cat > concat.txt << EOF
file 'seg1.mp4'
file 'seg2.mp4'
file 'seg3.mp4'
EOF
```

### Concatenar sin re-encoding

```bash
ffmpeg -y -f concat -safe 0 -i concat.txt -c copy VIDEO_FINAL.mp4
```

---

## 7. Verificación

### Duración del resultado

```bash
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 VIDEO_FINAL.mp4
```

### Información completa

```bash
ffprobe -v quiet -print_format json -show_format -show_streams VIDEO_FINAL.mp4
```

---

## 8. Limpieza

```bash
rm -f seg*.mp4 concat.txt VIDEO.json
# Conservar: VIDEO_words.json (referencia), VIDEO_FINAL.mp4 (resultado)
```

---

## Comparativa de herramientas de transcripción

| Herramienta | Velocidad | Calidad español | Word timestamps |
|-------------|-----------|-----------------|-----------------|
| MLX Whisper Turbo | ~7x | Buena | Sí |
| Stable Whisper Turbo | ~2x | Buena | Sí |
| Stable Whisper Medium | ~1.6x | Mejor puntuación | Sí |

---

## Troubleshooting

### Palabras cortadas

Aumentar el buffer:
```bash
# En vez de -0.3/+0.5, usar -0.5/+0.7
ffmpeg -y -ss [INICIO-0.5] -i VIDEO.mov -t [DURACION+1.2] ...
```

### Audio desincronizado después de concatenar

Re-encodear en vez de copy:
```bash
ffmpeg -y -f concat -safe 0 -i concat.txt -c:v libx264 -c:a aac VIDEO_FINAL.mp4
```

### JSON muy grande para leer

Usar el script de extracción o:
```bash
python3 -c "import json; print(len(json.load(open('VIDEO.json'))['segments']))"
# Ver cantidad de segmentos
```
