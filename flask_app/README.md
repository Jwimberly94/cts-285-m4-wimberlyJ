# Flask practice app

## Run it

Open a terminal at the repository root (the directory containing
`requirements.txt`) and run:

```sh
python -m pip install -r requirements.txt
python -m flask_app
```

In Codespaces, wait for port `5000` to appear in the **Ports** tab, then choose
**Open in Browser**. Locally, open <http://127.0.0.1:5000>. Stop the server
with `Ctrl+C`.

The practice page is `/`; the Memory Bank feature is at `/bank`. Set
`FLASK_SECRET_KEY` before using the app beyond local development.

## Project boundaries

The routes and template are in this folder. The app deliberately reuses
`dataman/logic.py` for practice rules and `dataman/store.py` for attempt state.
Attempt and Memory Bank state is saved in `dataman_store.json` at the
repository root. The Flask acceptance tests are in `tests/test_web.py`.
Shared presentation styles are in `flask_app/static/style.css`.
