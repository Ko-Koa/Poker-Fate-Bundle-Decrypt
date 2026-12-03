from pathlib import Path

from modules.binary_reader import BinaryReader
from .xor_stream import XorStream

M64 = 0xFFFFFFFFFFFFFFFF


class DecryptStream(BinaryReader):
    FILE_MAGIC = "XENC"
    HEADER_SIZE = 20
    SECRET = bytearray.fromhex("2E 49 8D 51 24 7D 03 92 F1 3E 69 28 53 3A 2B 7C")

    def __init__(self, src: bytearray):
        super().__init__(src)

    def is_encrypted_bundle_stream(self):
        if self.size < self.HEADER_SIZE:
            raise RuntimeError("File size too small")

        magic = self.read_string_from_bytes(4)
        if magic != self.FILE_MAGIC:
            raise RuntimeError(f"Fetch Error Magic: {magic}")

    @staticmethod
    def nonce_to_u64(nonce: bytes):
        low_u64 = 0
        high_u64 = 0
        shift = 0

        for i in range(8):
            byte_low = nonce[i]
            byte_high = nonce[i + 8]

            low_u64 = (low_u64 | (byte_low << shift)) & M64
            high_u64 = (high_u64 | (byte_high << shift)) & M64

            shift += 8

        return (low_u64 ^ high_u64) & M64

    def secret_seed(self):
        mixed_seed = 0
        shift = 0

        for i in range(8):
            obfuscated_byte = (self.SECRET[i] ^ 0x3D) & M64

            mixed_seed = (mixed_seed | (obfuscated_byte << shift)) & M64
            shift += 8

        return mixed_seed

    def create_decrypt_stream(self):
        nonce = self.read_bytes(0x10)
        nonce_u64 = self.nonce_to_u64(nonce)
        x = (nonce_u64 ^ (nonce_u64 >> 30)) & M64
        x = (x * 0xBF58476D1CE4E5B9) & M64
        x = (x ^ (x >> 27)) & M64
        mix = (x * 0x94D049BB133111EB) & M64
        seed = (mix ^ self.secret_seed() ^ (mix >> 31)) & M64
        return XorStream(src=self.remain_bytes, seed=seed)

    def decrypt(self, save_path: str | Path):
        save_path = Path(save_path)

        self.is_encrypted_bundle_stream()
        decrypt_stream = self.create_decrypt_stream()
        decrypt_stream.read()
        save_path.write_bytes(decrypt_stream.src)
        print(f"Save file: {save_path}")
