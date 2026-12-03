# job

A small, language-agnostic helper to run a build/job command and package the project into a ZIP for server deployment.

## Requirements

- Python 3.8 or newer
- The tools required by your job (for example, Node.js for an npm build)

## Create a deployment ZIP

Run the job first; the ZIP is created only if the job succeeds:

```bash
python3 deploy.py --job "npm run build"
```

The default output is `dist/deployment.zip`. Choose a different job, source directory, or output path as needed:

```bash
python3 deploy.py --job "python build.py" --source . --output dist/my-app.zip
```

Upload the resulting ZIP to your server and extract it in the application directory. The packager skips common development-only directories (`.git`, virtual environments, `node_modules`, and Python caches) and `.env` files. Add any required production dependencies or configuration using your server's deployment process; do not put secrets in the ZIP.
