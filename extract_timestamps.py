#!/usr/bin/env python3
"""Extrae timestamps limpios de stable-ts JSON para edición de video"""
import json
import sys

def extract_clean(input_file, output_file=None):
    with open(input_file, 'r') as f:
        data = json.load(f)

    result = []
    for seg in data.get('segments', []):
        segment = {
            'start': round(seg['start'], 2),
            'end': round(seg['end'], 2),
            'text': seg['text'].strip(),
            'words': []
        }
        if 'words' in seg:
            for w in seg['words']:
                segment['words'].append({
                    's': round(w['start'], 2),
                    'e': round(w['end'], 2),
                    'w': w['word'].strip()
                })
        result.append(segment)

    output = output_file or input_file.replace('.json', '_clean.json')
    with open(output, 'w') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"Guardado: {output}")
    return result

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Uso: python3 extract_timestamps.py archivo.json [salida.json]")
        sys.exit(1)
    extract_clean(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
