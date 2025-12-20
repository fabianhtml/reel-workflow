# Workflow: Reels "Los Ríos Fluye Circular"
## Guía Replicable para Producción de Videos

---

## 1. ESPECIFICACIONES

| Aspecto | Valor |
|---------|-------|
| **Duración** | 70-80 segundos |
| **Formato** | Vertical (9:16) + Horizontal (16:9) |
| **Estilo** | Testimonial, fluido, emotivo |
| **Subtítulos** | Obligatorios |

---

## 2. ESTRUCTURA PROBADA (75 seg)

```
┌────────────────────────────────────────────────────────────┐
│  GANCHO (0-7 seg)                                          │
│  → Frase de IMPACTO sobre cambio de hábito o resultado     │
│  → Debe enganchar inmediatamente                           │
├────────────────────────────────────────────────────────────┤
│  CONTEXTO (8-18 seg)                                       │
│  → Cuándo y cómo nació la idea                             │
│  → Quiénes son (sin nombres, solo rol/formación)           │
│  → Qué problema querían resolver                           │
├────────────────────────────────────────────────────────────┤
│  ACCIÓN (18-43 seg)                                        │
│  → Qué hace la empresa/emprendimiento                      │
│  → Proceso concreto (recolecta, procesa, envía)            │
│  → Tipos de materiales/residuos (lista corta)              │
│  → Método o diferenciador (ej: educación)                  │
├────────────────────────────────────────────────────────────┤
│  CONEXIÓN (44-58 seg)                                      │
│  → Refuerzo del cambio de hábito                           │
│  → "Nunca más vuelves atrás"                               │
│  → Ser pioneros / primeros / líderes                       │
├────────────────────────────────────────────────────────────┤
│  CIERRE (59-75 seg)                                        │
│  → Frase EMOTIVA de satisfacción personal                  │
│  → "Nos llega al alma" / "es un orgullo"                   │
│  → Conexión con el impacto mayor                           │
└────────────────────────────────────────────────────────────┘
```

---

## 3. PROCESO PASO A PASO

### Paso 1: Transcribir entrevista

**Opción recomendada - MLX Whisper (3.4x más rápido en Apple Silicon):**
```bash
mlx_whisper VIDEO.MOV --model mlx-community/whisper-large-v3-turbo --language es --output-format json
```

**Opción alternativa - Stable Whisper (CPU):**
```bash
python3 -m stable_whisper VIDEO.MOV --model turbo --language Spanish -o VIDEO.json
```

> **Comparativa de velocidad (audio 90 seg):**
> | Herramienta | Tiempo | Velocidad |
> |-------------|--------|-----------|
> | MLX Whisper Turbo | 12.5s | 7.2x |
> | Stable Whisper Turbo | 42.4s | 2.1x |

### Paso 2: Extraer texto con timestamps
```bash
python3 -c "
import json
with open('VIDEO.json', 'r') as f:
    data = json.load(f)
for seg in data.get('segments', []):
    print(f\"{seg['start']:.1f}-{seg['end']:.1f} | {seg['text']}\")
" > VIDEO_transcripcion.txt
```

### Paso 3: Identificar frases clave

Leer la transcripción y marcar frases para cada sección:

| Buscar | Para sección |
|--------|--------------|
| Frases sobre hábitos, cambios, "nunca más" | GANCHO |
| Año de inicio, origen, motivación | CONTEXTO |
| Descripción del proceso, materiales | ACCIÓN |
| "Pioneros", "primeros", orgullo regional | CONEXIÓN |
| Satisfacción, emoción, "alma", impacto | CIERRE |

**ELIMINAR:**
- Preguntas del entrevistador
- Presentación personal (nombre, cargo)
- Muletillas: "Bueno", "Mira", "Ya", "Sí", "Eh"
- Referencias a gobiernos/política
- Silencios largos

### Paso 4: Crear guión con timestamps

Formato:
```
GUIÓN: [Nombre del entrevistado/empresa]

GANCHO (0-7s)
"[Frase textual]"
Timestamp: XX.X - XX.X

CONTEXTO (8-18s)
"[Frase textual]"
Timestamp: XX.X - XX.X

ACCIÓN (18-43s)
"[Frase textual]"
Timestamp: XX.X - XX.X

CONEXIÓN (44-58s)
"[Frase textual]"
Timestamp: XX.X - XX.X

CIERRE (59-75s)
"[Frase textual]"
Timestamp: XX.X - XX.X
```

### Paso 5: Extraer segmentos de audio

**IMPORTANTE**: Buffer de -0.3s antes y +0.5s después para no cortar palabras.

```bash
# Fórmula: -ss [INICIO - 0.3] -t [DURACION + 0.8]

ffmpeg -y -ss [INICIO-0.3] -i VIDEO.MOV -t [DURACION+0.8] \
  -c:v libx264 -c:a aac -preset fast seg1_gancho.mp4

ffmpeg -y -ss [INICIO-0.3] -i VIDEO.MOV -t [DURACION+0.8] \
  -c:v libx264 -c:a aac -preset fast seg2_contexto.mp4

# ... repetir para cada segmento
```

### Paso 6: Concatenar

```bash
cat > concat.txt << EOF
file 'seg1_gancho.mp4'
file 'seg2_contexto.mp4'
file 'seg3_accion.mp4'
file 'seg4_conexion.mp4'
file 'seg5_cierre.mp4'
EOF

ffmpeg -y -f concat -safe 0 -i concat.txt -c copy VIDEO_REEL.mp4
```

### Paso 7: Verificar duración

```bash
ffprobe -v error -show_entries format=duration \
  -of default=noprint_wrappers=1:nokey=1 VIDEO_REEL.mp4
```

**Debe estar entre 70-80 segundos**

### Paso 8: Limpiar temporales

```bash
rm -f seg*.mp4 concat.txt VIDEO.json
```

---

## 4. BANCO DE FRASES POR SECCIÓN

### GANCHO - Frases que funcionan:
- "Una vez incorporado el hábito del reciclaje, ya no lo pueden dejar nunca más"
- "Si ya empezaste, nunca más vuelves atrás"
- "Transformamos lo que otros llaman basura en recursos"
- "Cada residuo tiene una segunda oportunidad"

### CONTEXTO - Elementos a incluir:
- Año de inicio (2017, 2018, etc.)
- Motivación personal ("queríamos resolver algo")
- Formación/experiencia ("tenemos formación ambiental")
- El problema que vieron

### ACCIÓN - Estructura recomendada:
1. Qué hace la empresa (una oración)
2. El proceso (recolecta → procesa → envía)
3. Lista de materiales (plásticos, cartones, vidrios...)
4. Diferenciador (método educativo, tecnología, etc.)

### CONEXIÓN - Frases de transición:
- "Nunca más vuelves atrás, no das un paso atrás"
- "El ser pioneros en la región..."
- "Las personas/empresas que incorporan el hábito no pueden volver atrás"

### CIERRE - Frases emotivas:
- "Nos llega de verdad al alma"
- "Es una gran satisfacción y alegría"
- "Haber sido parte de lo que está pasando"
- "Por un planeta más limpio para las futuras generaciones"

---

## 5. CHECKLIST DE PRODUCCIÓN

### Pre-producción
- [ ] Video original descargado
- [ ] Transcripción completa generada
- [ ] Frases clave identificadas para cada sección

### Guión
- [ ] GANCHO identificado (~7s)
- [ ] CONTEXTO identificado (~10s)
- [ ] ACCIÓN identificada (~25s)
- [ ] CONEXIÓN identificada (~14s)
- [ ] CIERRE identificado (~16s)
- [ ] Total estimado: 70-80s

### Producción
- [ ] Segmentos extraídos con buffer
- [ ] Palabras completas (no cortadas)
- [ ] Concatenación sin errores
- [ ] Duración verificada (70-80s)

### Calidad
- [ ] NO hay preguntas del entrevistador
- [ ] NO hay presentación personal
- [ ] NO hay muletillas al inicio de frases
- [ ] NO hay referencias políticas
- [ ] Fluye naturalmente
- [ ] Cierre emotivo (no institucional)

---

## 6. EJEMPLO: CIRCULA SUSTENTABLE

**Archivo**: IMG_7724.MOV
**Duración resultado**: 75 segundos

### Guión final:

**GANCHO (0-7s)**
> "Una vez aprendido e incorporado el hábito de la clasificación para el reciclaje, ya no lo pueden dejar nunca más."

**CONTEXTO (8-18s)**
> "La idea nació en el año 2017, junto a mi socia y amiga Loreto Galdámez. Queríamos resolver algo, teníamos una idea, ambos tenemos formación en el área ambiental."

**ACCIÓN (18-43s)**
> "La empresa gestiona los residuos, específicamente residuos domiciliarios reciclables, hacia plantas de proceso. Los recolecta desde los domicilios y empresas acá en Valdivia, los pretrata y los envía a plantas de valorización. Plásticos, cartones, vidrios, latas, hojalatas. Creamos un método educativo, si nosotros no enseñamos, no podemos realizar el servicio."

**CONEXIÓN (44-58s)**
> "Si ya empezaste a gestionar tus residuos para el reciclaje, nunca más vuelves atrás, no das un paso atrás. El ser pioneros en la región, en la gestión de residuos, específicamente en la recolección selectiva puerta a puerta o hacia el reciclaje,"

**CIERRE (59-75s)**
> "nos da a nosotros una gran satisfacción y una alegría y nos llega de verdad al alma el poder haber sido parte de lo que ahora está pasando respecto a la gestión de residuos en el país."

---

## 7. NOTAS IMPORTANTES

1. **El CIERRE debe ser emotivo**, no un llamado a la acción institucional. "Nos llega al alma" funciona mejor que "los invitamos a reciclar".

2. **Incluir lista de materiales** en la ACCIÓN hace el contenido más concreto y visual.

3. **"Pioneros"** es una palabra poderosa - buscarla en las entrevistas.

4. **El orden puede cambiar** - lo importante es que fluya naturalmente.

5. **Buffer generoso** - es mejor que sobre silencio a que se corten palabras.

---

## 8. ARCHIVOS

| Archivo | Conservar |
|---------|-----------|
| `VIDEO.MOV` | ✓ Original |
| `VIDEO_REEL.mp4` | ✓ Resultado |
| `VIDEO_transcripcion.txt` | ✓ Referencia |
| `*.json` | ✗ Temporal |
| `seg*.mp4` | ✗ Temporal |
| `concat.txt` | ✗ Temporal |

---

## 9. INSTALACIÓN DE HERRAMIENTAS

### Transcripción (elegir una)

**MLX Whisper (recomendado para Mac Apple Silicon):**
```bash
brew install uv
uv tool install mlx-whisper
```

**Stable Whisper (alternativa CPU):**
```bash
pip3 install stable-ts
```

### Edición de video
```bash
brew install ffmpeg
```

### Comparativa de modelos de transcripción

| Modelo | Velocidad | Calidad español | Forzar idioma |
|--------|-----------|-----------------|---------------|
| MLX Whisper Turbo | 7.2x | Buena | Sí |
| Stable Whisper Turbo | 2.1x | Buena | Sí |
| Stable Whisper Medium | 1.6x | Buena (con puntuación) | Sí |
| Parakeet MLX | 12x | Mala (mezcla idiomas) | No |

> **Nota:** Parakeet es más rápido pero no recomendado para español chileno porque mezcla idiomas incorrectamente.
