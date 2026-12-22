# RenderCheck

An early-stage, read-only quality checker for 3D product renders and image deliveries. It helps artists find common export mistakes before sending work to a client. No cloud account, network calls, or client assets are needed.

## What works in v0.1

- Scan PNG and JPEG files in a directory and all its subdirectories.
- Report exact width, height, image format, file size and actual alpha-channel content.
- Detect wrong resolution, unusable transparency, unreadable images and byte-identical duplicates.
- Export a CSV or JSON report without overwriting existing reports.
- Return a nonzero exit code when files need review, so studios can use it in automated checks.

## Usage

Python 3.11 or newer is required.

```sh
python -m pip install -r requirements.txt
python rendercheck.py ./renders --width 1840 --height 2216 --transparent --report review.csv
```

Use a different width and height for different projects, or omit the flags when resolution may vary. The transparency check does **not** judge artistic quality or whether the floor is excluded; it only checks visible and transparent pixels. A shadow catcher render may also pass it. Review important images visually before delivery.

Never place confidential work in a public repository. Sample filenames and tests use synthetic, generated images only.

## Tests

```sh
python -m unittest discover -s tests -v
```

## Roadmap / contributions welcome

- Configurable rules per SKU or asset type.
- Distinguish shadow-only and product-only passes.
- Exact pixel coverage / clipping indicators and a comparison preview.
- Optional Blender add-on and a graphical interface.
- Cross-platform testing and documentation in Portuguese.

This is a new starter project. No adoption statistics, external contributors, or downloads are claimed.

## Português (Brasil)

O RenderCheck verifica automaticamente a resolução, transparência real, integridade e duplicidade de renders antes do envio. Não altera nenhuma imagem. A primeira versão é de linha de comando e já tem testes automatizados. A ideia é evoluir com uma interface e integração opcional com o Blender.
