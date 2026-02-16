# GrowBiz v3 – Part 04: Factory CLI v3 (Minimal, Working)

This package gives you a working command-line generator that turns a **client JSON** into a ready-to-deploy website folder.

## What it does
- Reads an input JSON (client export)
- Copies template `templates/biz-onepage/`
- Writes a customized `content.json`
- Outputs a website folder inside `sites/`

## Folder layout
- `factory.py` – the CLI
- `templates/biz-onepage/` – template files (static)
- `inputs/sample_client.json` – sample client data
- `sites/` – generated client sites

## Quick start (Windows / Mac / Linux)
1) Unzip
2) Open terminal in the folder `growbiz_factory_cli_v3`
3) Run:
   - `python factory.py --input inputs/sample_client.json`

Output appears in `sites/CL-0001-amigos-kinyozi-nailbar/`

## Quick start (Android / Termux)
1) Install python in Termux: `pkg install python -y`
2) Go to the folder and run:
   - `python factory.py --input inputs/sample_client.json`

## How to use with Part 01 / Part 02
- From the Registry, export a single client as JSON (or copy values into JSON).
- Onboarding answers map directly into the input JSON fields.

## Deploy
- Netlify: drag the generated site folder into Netlify
- Vercel: push the generated folder to GitHub, import into Vercel (Framework: Other)

## Next Part (Part 05)
**Deploy Helper (Vercel/Netlify) + URL write-back**
- a helper that runs deployment commands and saves the live URL into a results file that you can paste back into the Registry.
