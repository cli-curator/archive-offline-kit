# 第三方组件声明

**本仓库不包含任何我们自己开发的软件。** 下面每个组件都归其作者所有，本仓库只做原样再分发（未修改任何字节）。

---

## 1. 7-Zip 26.06

| | |
|---|---|
| 作者 | Igor Pavlov |
| 版权 | Copyright (C) 1999-2026 Igor Pavlov |
| 许可 | **GNU LGPL-2.1-or-later**（主许可）；部分代码为 **LGPL + unRAR 限制**；部分为 **BSD 3-clause** |
| 上游 | <https://www.7-zip.org/download.html> |
| 发布页 | <https://github.com/ip7z/7zip/releases/tag/26.06> |
| 再分发文件 | `upstream/7z2606-linux-x64.tar.xz`（SHA256 `2b539cf0…2ea62e`，与上游资产逐字节一致） |

**许可原文位置**：`7z2606-linux-x64.tar.xz` 解包后根目录的 `License.txt`，随包一起分发，未做删改。

### unRAR 限制（唯一需要注意的条款）

7-Zip 中处理 RAR 格式的那部分代码，除 LGPL 外还附加一条限制：

> 该代码不得用于逆向工程 RAR 压缩算法，也不得用于开发 RAR 压缩器。

**正常解压 RAR 文件不受影响**，商业环境使用也不受影响。只有"拿它去做一个 RAR 压缩工具"才是被禁止的。

### LGPL 合规说明

本仓库以**独立文件、未修改**的形式再分发 7-Zip 二进制，不与任何其他代码静态链接。使用者若需替换该组件，直接删除 `upstream/` 与安装目录下的 `7z/` 即可，其余部分不受影响。这满足 LGPL 关于"可替换性"的要求。

---

## 2. CPython 3.12.16

| | |
|---|---|
| 作者 | Python Software Foundation |
| 版权 | Copyright (c) 2001-2026 Python Software Foundation. All rights reserved. |
| 许可 | **PSF-2.0**（Python Software Foundation License Version 2） |
| 上游 | <https://www.python.org/> |
| 许可全文 | <https://docs.python.org/3/license.html> |
| 再分发文件 | `upstream/cpython-3.12.16+20261210-x86_64-unknown-linux-gnu-install_only.tar.gz`（SHA256 `d9f25421…650122`，与上游 `SHA256SUMS` 一致） |

PSF-2.0 允许再分发，要求保留版权声明与许可声明。声明文件在解包后的 `python/lib/python3.12/LICENSE.txt`。

---

## 3. python-build-standalone（Linux 构建来源）

| | |
|---|---|
| 维护者 | Astral（`astral-sh`） |
| 许可 | **MPL-2.0**（构建脚本与补丁） |
| 上游 | <https://github.com/astral-sh/python-build-standalone> |
| 发布页 | <https://github.com/astral-sh/python-build-standalone/releases/tag/20261210> |

本仓库使用的 CPython Linux 构建由该项目产出。它的价值在于：可复现、自包含、不依赖系统 Python，解压即用。

---

## 4. 本仓库自己的部分

| | |
|---|---|
| 内容 | `install.sh`、`test_toolchain.py`、`README.md`、`SHA256SUMS.txt`、`manifest.json`、本文件 |
| 许可 | **MIT**，见 [`LICENSE`](LICENSE) |

**MIT 只覆盖这些脚本和文档，不覆盖 `upstream/` 里的任何二进制。**

---

## 上游哈希对照（可自行复核）

```bash
# 7-Zip：与 GitHub 发布资产比对
curl -fsSL -o /tmp/up.tar.xz https://github.com/ip7z/7zip/releases/download/26.06/7z2606-linux-x64.tar.xz
sha256sum /tmp/up.tar.xz
# 应为 2b539cf067b2ad48e1baa5093dbaa8818b73542d1222a0ffde9dc5f2922ea62e

# CPython：与上游 SHA256SUMS 比对
curl -fsSL https://github.com/astral-sh/python-build-standalone/releases/download/20261210/SHA256SUMS \
  | grep '3.12.16+20261210-x86_64-unknown-linux-gnu-install_only.tar.gz'
# 应为 d9f2542139c783f5a26c42fec82b6a3cb0b1a3bef3b3863e3db9e7d67b650122
```

两条都对得上，说明你手上的文件和上游官方发布的是同一份。
