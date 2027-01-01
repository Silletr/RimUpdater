import re
from pathlib import Path
from platform import system
from shutil import which
from subprocess import PIPE, STDOUT, Popen
from tkinter import Tk, filedialog
from xml.etree import ElementTree

from loguru import logger

logger.add("steamcmd_installer.log", colorize=True)
system = system()


#    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#    ┃                           Define SteamCMD .exe file                           ┃
#    ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
def define_smd() -> str:
    if system == "Linux":
        path = which("steamcmd")
    elif system == "Windows":
        path = which("steamcmd.exe")
    else:
        raise OSError(f"Unsupported (for now, at least) OS: {system}")

    if not path:
        logger.critical("SteamCMD isn't found in your PATH!")
        raise FileNotFoundError("SteamCMD executable isn't in your PATH!")

    return path


#    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#    ┃        Define function to select folder with Rim's mods' folder later         ┃
#    ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛


def select_folder() -> Path | None:
    root = Tk()
    root.withdraw()

    try:
        folder = filedialog.askdirectory(
            title="Select RimWorld mods folder",
            mustexist=True,
        )
        return Path(folder) if folder else None
    finally:
        root.destroy()


#    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#    ┃                     Get installed RimWorld Workshop mods                      ┃
#    ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛


def get_installed_mods(mods_folder: Path) -> list[int]:
    mods = []

    for folder in mods_folder.iterdir():
        if not folder.is_dir():
            continue

        if folder.name.isdigit():
            mods.append(int(folder.name))
        else:
            logger.warning(
                f"Skipping non-numeric folder: {folder.name}. "
                "Please reinstall it manually — I only handle Workshop mods!"
            )

    return mods


#    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#    ┃                    Get mod name to use it in downloading,                     ┃
#    ┃                    to display it during installation mod,                     ┃
#    ┃           to debug any issues with exact mod, not with whole bunch            ┃
#    ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
def get_mod_name(mod_id: int, mods_folder: Path) -> str:
    about_xml = mods_folder / str(mod_id) / "About" / "About.xml"

    try:
        root = ElementTree.parse(about_xml).getroot()
        return root.findtext("name") or str(mod_id)

    except (ElementTree.ParseError, OSError) as e:
        logger.warning(f"Error reading About.xml for mod {mod_id}: {e}")
        return str(mod_id)


#    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#    ┃    Download to divided folder, to copy-paste after Rim's folder is defined    ┃
#    ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
def download_to_temp(
    path_to_save: Path | None = None,
    mods_folder: Path | None = None,
) -> tuple[Path, Path, list[int]] | None:
    # Command to use:
    """
    login anonymous <- to login into SteamCMD
    workshop_download_item 294100 X <- where 294100 = Rimworld SteamID, X = Mod WorkshopID
    validate <- to make sure everything installed just as need I think (if u want)
    """
    if path_to_save is None:
        path_to_save = Path.home() / "RimUpdater" / "temp"
        path_to_save.mkdir(parents=True, exist_ok=True)

    if mods_folder is None:
        mods_folder = select_folder()

        if mods_folder is None:
            logger.warning("Folder selection cancelled.")
            return None

    mods_list = get_installed_mods(mods_folder)

    logger.info(
        f"Installed mods folder: {mods_folder} | "
        f"Temporary folder: {path_to_save} | "
        f"Found {len(mods_list)} mods"
    )

    return path_to_save, mods_folder, mods_list


#    ┏━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┓
#    ┃       Spawn one process of SteamCMD defined from define_smd() function        ┃
#    ┗━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━┛
def spawn_steamcmd(
    path_to_save: Path,
    mods_list: list[int],
    mods_folder: Path,
    max_attempts: int = 3,
) -> None:
    steamcmd_path = define_smd()
    logger.info(f"SteamCMD found at: {steamcmd_path}")

    names = {mod_id: get_mod_name(mod_id, mods_folder) for mod_id in mods_list}
    script = path_to_save.resolve() / "download.txt"

    done: set[int] = set()
    unavailable: set[int] = (
        set()
    )  # "No match": retrying usually won't help, so check if this mod still on Workshop

    for attempt in range(1, max_attempts + 1):
        pending = [m for m in names if m not in done and m not in unavailable]
        if not pending:
            break

        logger.info(
            f"Attempt {attempt}/{max_attempts}: {len(pending)} mods to download"
        )

        script.write_text(
            "\n".join(
                [
                    "@ShutdownOnFailedCommand 0",
                    f'force_install_dir "{path_to_save.resolve()}"',
                    "login anonymous",
                    *(f"workshop_download_item 294100 {m}" for m in pending),
                    "quit",
                ]
            )
            + "\n",
            encoding="utf-8",
        )

        with Popen(
            [steamcmd_path, "+runscript", str(script)],
            stdout=PIPE,
            stderr=STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
        ) as process:
            for line in process.stdout:
                logger.debug(line.rstrip())

                success = re.search(r"Success\. Downloaded item (\d+)", line)
                if success and (mod_id := int(success.group(1))) in names:
                    done.add(mod_id)
                    logger.success(
                        f"[{len(done)}/{len(names)}] {names[mod_id]} ({mod_id}) installed!"
                    )

                no_match = re.search(r"Download item (\d+) failed \(No match\)", line)
                if no_match:
                    unavailable.add(int(no_match.group(1)))

        if process.returncode != 0:
            logger.error(f"SteamCMD finished with code {process.returncode}")

    for mod_id, name in names.items():
        if mod_id in unavailable:
            logger.warning(f"Mod {name} ({mod_id}) not found in Workshop (No match)")
        elif mod_id not in done:
            logger.warning(
                f"Mod {name} ({mod_id}) failed after {max_attempts} attempts"
            )
