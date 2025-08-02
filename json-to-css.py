import json
import os
import sys


def generate_css(data_brand: str, primitives: dict, tokens: dict) -> str:
    output_lines = []

    output_lines.append(f'[data-brand="{data_brand}"] {{')
    output_lines.append('    &:root,')
    output_lines.append('    &::before,')
    output_lines.append('    &::after,')
    output_lines.append('    &::backdrop {')

    # === LIGHT MODE ===
    for category, modes in primitives.items():
        light = modes.get("Light")
        if isinstance(light, dict):
            write_color_block(output_lines, light, f"{category} - Light")

    for category, modes in tokens.items():
        light = modes.get("Light")
        if isinstance(light, dict):
            write_color_block(output_lines, light, f"{category} - Light Tokens")

    output_lines.append('    }\n')

    # === DARK MODE ===
    output_lines.append('    &[data-theme="dark"],')
    output_lines.append('    &[data-theme="dark"] *::before,')
    output_lines.append('    &[data-theme="dark"] *::after,')
    output_lines.append('    &[data-theme="dark"] *::backdrop {')

    for category, modes in primitives.items():
        dark = modes.get("Dark")
        if isinstance(dark, dict):
            write_color_block(output_lines, dark, f"{category} - Dark")

    for category, modes in tokens.items():
        dark = modes.get("Dark")
        if isinstance(dark, dict):
            write_color_block(output_lines, dark, f"{category} - Dark Tokens")

    output_lines.append('    }')
    output_lines.append('}')

    return "\n".join(output_lines)


def write_color_block(output_lines, color_dict, label):
    output_lines.append(f'        /* {label} */')
    for varname, props in color_dict.items():
        raw_value = props.get("value", "").rstrip(";")
        # Tokenverweise (z. B. "{Color-Primitives.Gray.Light.--color-gray-100}")
        if raw_value.startswith("{") and raw_value.endswith("}"):
            inner = raw_value.strip("{}")
            ref = inner.split(".")[-1]  # z. B. "--color-gray-100"
            value = f"var({ref})"
        else:
            value = raw_value
        output_lines.append(f'        {varname}: {value};')
    output_lines.append('')


input_files = sys.argv[1:]

if not input_files:
    print("Bitte mindestens eine JSON-Datei angeben.")
    sys.exit(1)

for json_file_path in input_files:
    if not os.path.isfile(json_file_path):
        print(f"⚠ Datei nicht gefunden: {json_file_path}")
        continue

    try:
        with open(json_file_path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except Exception as e:
        print(f"⚠ Fehler beim Lesen von '{json_file_path}': {e}")
        continue

    primitives = data.get("Color-Primitives")
    tokens = data.get("Color-Tokens")
    if not isinstance(primitives, dict) or not isinstance(tokens, dict):
        print(f"⚠ '{json_file_path}' enthält keine gültige Struktur.")
        continue

    data_brand = os.path.splitext(os.path.basename(json_file_path))[0]
    css_output = generate_css(data_brand, primitives, tokens)

    css_filename = f"{data_brand}.css"
    try:
        with open(css_filename, "w", encoding="utf-8") as css_file:
            css_file.write(css_output)
        print(f"✔ CSS-Datei '{css_filename}' erfolgreich erstellt.")
    except IOError as e:
        print(f"⚠ Fehler beim Schreiben von '{css_filename}': {e}")