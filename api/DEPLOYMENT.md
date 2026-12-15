# Deploy the ACC API

Source the professor's [December 2 API studio](https://github.com/jasontpv/DS2002FA26/blob/main/notebooks/08-capstone-acc/2026-12-02%20%E2%80%94%20Building%20and%20Publishing%20Your%20API%20%E2%80%94%20Studio.ipynb) and [PythonAnywhere demo](https://github.com/jasontpv/DS2002FA26/tree/main/notebooks/08-capstone-acc/pythonanywhere-demo).

## Prepare the files

Upload api/main.py, api/requirements.txt, and the root acc.db together into /home/junseo25/my_fastapi. Keep a copy of any existing main.py before replacing it. Confirm that acc.db is not empty and that its size agrees with the root database from the same final run.

main.py normally reads acc.db beside the file. Its parent-folder fallback lets the same code read the repository's root database during local development. ACC_DB_PATH can select a different copy explicitly. Deploy the same database that passed the notebook checks.

## Install the class packages

In a PythonAnywhere Bash console, activate the existing environment or create it if it is missing.

```bash
workon my_venv
pip install -r /home/junseo25/my_fastapi/requirements.txt
```

For a new environment, the class example uses the following commands.

```bash
mkvirtualenv my_venv --python=python3.10
pip install -r /home/junseo25/my_fastapi/requirements.txt
```

## Create or reload the site

Check the existing site before creating another one.

```bash
pa website get --domain junseo25.pythonanywhere.com
```

The class ASGI command is below. Use the create command only if the domain has no existing ASGI site. Keep the DOMAIN_SOCKET expression exactly as written.

```bash
pa website create --domain junseo25.pythonanywhere.com --command '/home/junseo25/.virtualenvs/my_venv/bin/uvicorn --app-dir /home/junseo25/my_fastapi --uds ${DOMAIN_SOCKET} main:app'
```

After changing the code or database, reload the existing site.

```bash
pa website reload --domain junseo25.pythonanywhere.com
```

The pa command uses the account's existing PythonAnywhere authentication. Do not put an API token or password in this repository. If authentication has not been set up, the account owner should complete that step.

## Check the result

Open https://junseo25.pythonanywhere.com/docs and try all five routes. From your own computer run python api/check_routes.py. The notebook also compares all 18 API summaries with its Q1 result and stops if the database copies disagree.

If the server fails, inspect /var/log/junseo25.pythonanywhere.com.error.log. A missing or empty database returns 503. Unknown ACC teams return 404, and invalid leader statistics return 400.

This app has no outbound requests and does not need access to ESPN or Torvik from PythonAnywhere. Only the local notebook refreshes the sources.
