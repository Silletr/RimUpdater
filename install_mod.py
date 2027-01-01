from pathlib import Path
from shutil import move, rmtree

from loguru import logger

logger.add("install_mod.py.log", level="INFO")


def move_mods_to_rim(path_to_save: Path, mods_folder: Path) -> None:
    workshop_folder = path_to_save / "steamapps/workshop/content/294100"
    backup_folder = path_to_save / "backup"

    if not workshop_folder.is_dir():
        logger.error(
            """Nothing was downloaded, nothing to move,
        check if SteamCMD worked successfully (should be something like:
        ~/.local/share/Steam/steamapps/workshop/content/294100
        check if there's any folder with 9-to-ten-digit name (usual Workshop mod's Steam folder name))
        """
        )
        return

    backup_folder.mkdir(exist_ok=True)

    for mod_folder in workshop_folder.iterdir():
        if not mod_folder.is_dir():
            continue

        destination = mods_folder / mod_folder.name

        if destination.exists():
            backup = backup_folder / mod_folder.name
            if backup.exists():
                rmtree(backup)  # drop the previous backup
            move(destination, backup)

        move(mod_folder, destination)
        logger.info(f"Installed {mod_folder.name} to {destination}")
