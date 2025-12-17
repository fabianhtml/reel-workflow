# Reel Workflow

Workflow para convertir entrevistas en video a reels de <60 segundos con estructura HOOK-first.

## Requisitos

```bash
pip install stable-ts
brew install ffmpeg  # o apt install ffmpeg
```

## Estructura del Reel

1. **HOOK** - La frase más impactante (de cualquier parte del video)
2. **Descripción** - Qué hace el emprendimiento
3. **Productos** - Variedades/ofertas específicas
4. **Mensaje** - Experiencia, trayectoria, valores
5. **CTA** - Llamada a la acción

> **Importante**: NO incluir presentación personal (nombre + empresa va en GC visual separado)

## Workflow Completo

### 1. Transcribir

```bash
python3 -m stable_whisper VIDEO.MOV --model turbo --language Spanish -o VIDEO.json
```

### 2. Convertir a JSON limpio

```bash
python3 extract_timestamps.py VIDEO.json VIDEO_clean.json
```

### 3. Analizar y seleccionar segmentos

Leer `VIDEO_clean.json` y seleccionar:
- **HOOK**: frase corta e impactante (puede estar al final)
- Segmentos para: descripción, productos, mensaje, CTA
- Total < 60s
- Evitar muletillas: "Bueno", "Mira", "Ya", "Sí"

### 4. Extraer segmentos (+0.2s buffer)

```bash
ffmpeg -y -ss [START] -i VIDEO.MOV -t [DURATION+0.2] -c:v libx264 -c:a aac -preset fast seg1.mp4
ffmpeg -y -ss [START] -i VIDEO.MOV -t [DURATION+0.2] -c:v libx264 -c:a aac -preset fast seg2.mp4
ffmpeg -y -ss [START] -i VIDEO.MOV -t [DURATION+0.2] -c:v libx264 -c:a aac -preset fast seg3.mp4
ffmpeg -y -ss [START] -i VIDEO.MOV -t [DURATION+0.2] -c:v libx264 -c:a aac -preset fast seg4.mp4
```

### 5. Concatenar

```bash
cat > concat.txt << EOF
file 'seg1.mp4'
file 'seg2.mp4'
file 'seg3.mp4'
file 'seg4.mp4'
EOF

ffmpeg -y -f concat -safe 0 -i concat.txt -c copy VIDEO_REEL.mp4
```

### 6. Verificar duración

```bash
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 VIDEO_REEL.mp4
```

### 7. Limpiar temporales

```bash
rm -f seg*.mp4 concat.txt VIDEO.json VIDEO_clean.json
```

## Tips para seleccionar HOOK

- Números impactantes: "más de 300 tipos", "15 años"
- Paradojas: "la cervecería pequeña más grande"
- Producto único: "murta, el oro blanco"
- Emoción: "todo su cariño y esfuerzo"
- Diferenciador: "bebida fermentada más antigua del planeta"

## Ejemplo

**Video**: Cervecería artesanal (2 min)

| Timestamp | Contenido | Uso |
|-----------|-----------|-----|
| 0:15 | "Hola soy Juan de Cervecería Sur" | ❌ No usar intro |
| 0:45 | "llevamos 10 años perfeccionando" | ✅ HOOK |
| 1:00 | "tenemos 4 variedades: IPA, Stout..." | ✅ Productos |
| 1:30 | "los invitamos a probar" | ✅ CTA |

**Resultado**: ~18s de reel efectivo

## Archivos

```
VIDEO.MOV          # Original (conservar)
VIDEO_REEL.mp4     # Reel final (conservar)
*.json, seg*.mp4   # Temporales (eliminar)
```
