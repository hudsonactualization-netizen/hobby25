# GrowBiz v3 – Part 05: Deploy Helper + URL Write-back (Working)

This package deploys a generated site folder and saves the live URL in a file you can paste back into the Registry.

## What you get
- `deploy.py` – deploy helper (recommended)
- `outputs/deploy_result.json` – result file (created after running)
- `outputs/deploy_result.csv` – paste-friendly output (created after running)
- `scripts/` – optional bash scripts for Vercel/Netlify

## Recommended provider: Vercel
### Requirements
- Node.js installed
- Install Vercel CLI: `npm i -g vercel`
- Login once: `vercel login`

### Run (Vercel)
From the folder containing `deploy.py`:
`python deploy.py --site "<path-to-generated-site>" --provider vercel --prod --client_id CL-0001 --site_id ST-0001`

Example site path (from Part 04 output):
`sites/CL-0001-amigos-kinyozi-nailbar`

After running, open:
- `outputs/deploy_result.json`
- `outputs/deploy_result.csv`

Copy the `deploy_url` into the Part 01 Registry tab **Sites.deploy_url**.

## Netlify option
If you prefer Netlify but don’t have Netlify CLI, this helper prints the exact command to run.
- Install Netlify CLI: `npm i -g netlify-cli`
- Run:
`python deploy.py --site "<path-to-generated-site>" --provider netlify`

Then execute the printed command.

## Next Part (Part 06)
**Registry Sync Helpers**
- a small tool to export one client from the Registry into the JSON format needed by Part 04
- and a tool to import deploy results back into a “paste-ready” Sites row update
