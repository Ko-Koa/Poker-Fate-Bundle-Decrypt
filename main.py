from pathlib import Path

from modules.stream.decrypt_stream import DecryptStream


def decrypt_bundle(file_folder: Path | str, save_folder: Path | str):
    file_folder = Path(file_folder)
    save_folder = Path(save_folder)
    save_folder.mkdir(parents=True, exist_ok=True)

    bundles = sorted(file_folder.glob("*.bundle"))
    if not bundles:
        print(f"No bundle files found in {file_folder}")
        return

    for bundle_path in bundles:
        dec_stream = DecryptStream(bytearray(bundle_path.read_bytes()))
        dec_stream.decrypt(save_folder / bundle_path.name)

    print(f"Decrypted {len(bundles)} bundles to {save_folder}")


if __name__ == '__main__':
    decrypt_bundle("./assets", "./output")
