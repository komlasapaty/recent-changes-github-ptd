# Wikipedia in motion

A Flask app showing the latest 20 English Wikipedia article edits. No database.
Each refresh fetches the public MediaWiki API with an explicit User-Agent
and a 15-second timeout.

## Local setup (WSL2 / Linux)

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
flask --app app run
```

Open http://127.0.0.1:5000. Stop with Ctrl+C.
For a production-server check, run:
```bash
gunicorn --bind 127.0.0.1:8000 app:app
```

The root page returns HTTP 502 with a friendly message if the upstream API fails.
/healthz checks the Flask process without requesting Wikipedia.

## Deployment test

Target Toolforge tool: recent-changes-github-ptd.
The Procfile starts Gunicorn on port 8000.
toolforge.yaml defines a webservice built from this public repository's main
branch. It uses the Procfile web command and checks /healthz. source_url points
to this configuration on main so configuration changes are fetched on deployment.

The configuration was checked against the Components API schema at commit
f6b586021e4efffd3e08a98a109c0b7ef9b1eaaf. This is local schema validation,
not an end-to-end Toolforge deployment test.

### Initial manual deployment (after publishing main)

On Toolforge, become the tool account first:

```bash
become recent-changes-github-ptd
curl --fail --silent --show-error --location \
  https://raw.githubusercontent.com/komlasapaty/recent-changes-github-ptd/main/toolforge.yaml \
  --output /tmp/recent-changes-github-ptd-toolforge.yaml
toolforge config create /tmp/recent-changes-github-ptd-toolforge.yaml
toolforge config show
toolforge deploy create
toolforge deploy show
```

Run each command only if the preceding command succeeds. Check config show
points to the expected GitHub repository and main branch before creating the
deployment. Note the deployment ID; use toolforge deploy show DEPLOYMENT_ID to
follow that specific deployment until it succeeds.

Open https://recent-changes-github-ptd.toolforge.org/ and verify the edit list.
The /healthz endpoint should return HTTP 200.

The maintainer confirmed the initial manual deployment succeeded and the live
app displayed correctly.

### GitHub Actions

Store the tool's deployment token as the repository Actions secret
TOOLS_DEPLOY_TOKEN. The workflow in .github/workflows/deploy-to-toolforge.yml
requests a deployment on pushes to main, including merges. Pull requests and
other branches do not trigger it. No checkout or SSH credentials are needed
by the workflow: Toolforge fetches the configured public repository.

A green workflow confirms request acceptance, not deployment completion.
Check toolforge deploy show in the tool account and verify the live application.
After publishing this change, expect the footer to read "version 2".
Avoid overlapping requests while testing. The workflow does not wait for
Toolforge completion or cancel a remote deployment when a run is cancelled.

Never commit credentials.

For a visible deployment test, change "version 1" in templates/index.html,
then check the live page after deployment.
