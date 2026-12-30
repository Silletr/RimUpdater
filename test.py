from install_mod import move_mods_to_rim
from steamcmd_install import download_to_temp, spawn_steamcmd


def main():
    result = download_to_temp()

    if result is None:
        return

    path_to_save, mods_folder, mods_list = result

    spawn_steamcmd(
        path_to_save=path_to_save,
        mods_list=mods_list,
        mods_folder=mods_folder,
    )
    move_mods_to_rim(path_to_save, mods_folder)


if __name__ == "__main__":
    main()
