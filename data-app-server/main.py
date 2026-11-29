import socket
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse

from data_app_server.datamodels.app_state import AppState
from data_app_server.datamodels.folder_info import FolderInfo
from data_app_server.io.load import get_active_data_folder, load_app_cfg, load_jinja

TEMPLATE_DIR = Path("templates")

# CONSTANT STATE
app = FastAPI()
state = AppState(config=load_app_cfg())


def _load():
    state.config = load_app_cfg()
    try:
        data_folders = [
            FolderInfo.load(d, state.config.data_globs)
            for d in sorted(state.config.data_root.iterdir())
        ]
    except FileNotFoundError as err:
        raise HTTPException(404, detail=str(err))
    state.data_dir = get_active_data_folder(data_folders)


_load()


@app.get("/reload", response_class=RedirectResponse)
def reload():
    _load()
    return RedirectResponse("/")


@app.get("/", response_class=HTMLResponse)
def welcome():
    templ_welcome = load_jinja(TEMPLATE_DIR / "welcome.jinja2")

    hostname = socket.gethostname()
    try:
        data_folders = [
            FolderInfo.load(d, state.config.data_globs)
            for d in sorted(state.config.data_root.iterdir())
        ]
    except FileNotFoundError as err:
        raise HTTPException(404, detail=str(err))

    return templ_welcome.render(
        hostname=hostname,
        cfg_str=str(state.config),
        data_dir=state.data_dir,
        data_folders=data_folders,
    )


@app.get("/items/{item_id}")
def read_item(item_id: int, q: str | None = None):
    return {"item_id": item_id, "q": q}


def main() -> None:

    _load()

    print("Hello from data-app-server!")
    print(state)
