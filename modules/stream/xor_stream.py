from modules.binary_reader import BinaryReader

M64 = 0xFFFFFFFFFFFFFFFF


class XorStream(BinaryReader):
    def __init__(self, src: bytearray, seed: int):
        self.seed = seed
        super().__init__(src)

    def gen_key_block(self, block_index: int, length: int) -> bytearray:
        key = bytearray(length)
        v8 = (self.seed - 0x61C8864680B583EB * block_index) & M64
        for index in range(length):
            t = (v8 ^ ((v8 << 13) & M64)) & M64
            v10 = (t ^ (t >> 7)) & M64
            v8 = (v10 ^ ((v10 << 17) & M64)) & M64
            key[index] = v10 & 0xFF
        return key

    def read(self) -> bytearray:
        total_size = self.size
        if total_size < 1:
            return self.src

        for start_pos in range(0, total_size, 64):
            block_index = start_pos >> 6
            chunk_len = min(64, total_size - start_pos)

            key_block = self.gen_key_block(block_index, chunk_len)

            for i in range(chunk_len):
                self.src[start_pos + i] ^= key_block[i]

        self.add_offset(total_size)

        return self.src
