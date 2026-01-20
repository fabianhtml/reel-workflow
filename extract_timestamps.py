#!/usr/bin/env python3
"""Extrae palabras con timestamps de Whisper JSON para edición de video."""
import json
import sys

def extract_words(input_file, output_file=None):
    """Extrae solo palabras con start/end de un JSON de Whisper."""
    with open(input_file, 'r') as f:
        data = json.load(f)

    words = []
    for seg in data.get('segments', []):
        for w in seg.get('words', []):
            words.append({
                'word': w['word'].strip(),
                'start': round(w['start'], 2),
                'end': round(w['end'], 2)
            })

    output = output_file or input_file.replace('.json', '_words.json')
    with open(output, 'w') as f:
        json.dump(words, f, ensure_ascii=False, indent=2)

    duration = words[-1]['end'] if words else 0
    print(f"Extraídas {len(words)} palabras ({duration:.1f}s) → {output}")
    return words

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Uso: python3 extract_timestamps.py VIDEO.json [salida.json]")
        print("\nGenera un JSON limpio solo con palabras y timestamps:")
        print('  [{"word": "Hola", "start": 0.0, "end": 0.5}, ...]')
        sys.exit(1)
    extract_words(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
