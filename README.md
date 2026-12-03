# Poker Fate Tools

用于 Poker Fate 游戏的 bundle 资源解密。

## 项目结构

```
poker-fate-tools/
├── main.py                    # 入口：decrypt_bundle 批量解密函数
├── pyproject.toml             # 项目配置（uv 管理）
├── assets/                    # 待解密的 bundle 资源（不入库）
└── modules/
    ├── binary_reader.py       # 二进制读取基类
    └── stream/
        ├── decrypt_stream.py  # DecryptStream：解析 XENC 头并生成解密流
        └── xor_stream.py      # XorStream：异或流解密
```

## 环境创建

要求 Python >= 3.11，使用 [uv](https://docs.astral.sh/uv/) 管理环境：

```bash
uv sync
```

运行：

```bash
uv run main.py
```

## 使用方法

`decrypt_bundle(file_folder, save_folder)` 会扫描 `file_folder` 下所有 `*.bundle` 文件，逐个解密并保存到 `save_folder`
（不存在时自动创建）：

```python
from pathlib import Path

from main import decrypt_bundle

decrypt_bundle(Path("./assets"), Path("./output"))
```

默认入口 `python main.py` 即执行 `decrypt_bundle("./assets", "./output")`。
