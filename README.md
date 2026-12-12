# archive-offline-kit

**中文** · [English](README.en.md)

**机器上没有 `unzip`、没有 `python3` 时，先把这个包给它。** 7-Zip 26.06 + CPython 3.12.16 离线安装，装完自动跑 8 项自检：

![安装即自检：8 项通过，0 项失败（真实输出）](docs/demo.png)

**这个仓库唯一原创的东西，是下面这张核对表。**

> ## ⚠️ 这里没有一样东西是我们写的
>
> 这不是一个"项目"，是一个**收集 + 核对 + 打包**的产物。
>
> | 组件 | 作者 | 许可 |
> |---|---|---|
> | **7-Zip 26.06** | Igor Pavlov | LGPL-2.1+（部分代码含 unRAR 限制） |
> | **CPython 3.12.16** | Python Software Foundation | PSF-2.0 |
> | **Linux 构建** | [astral-sh/python-build-standalone](https://github.com/astral-sh/python-build-standalone) | MPL-2.0（构建脚本） |
>
> 我们只做了三件事：**把它们挑出来、核对来源、打成一个包**。省掉的是你搜索和下载的十分钟，不是写代码的功夫。
> 要找"作者"，去上面那三个链接；要提 issue，先看是不是上游的问题。

---

## 我们核对过来源（这是这个包的全部价值）

两个文件都跟上游官方发布的哈希**逐字节一致**，不是"看起来像"：

| 文件 | SHA256 | 上游官方值 | 结果 |
|---|---|---|---|
| `7z2606-linux-x64.tar.xz` | `2b539cf0…2ea62e` | [ip7z/7zip v26.06](https://github.com/ip7z/7zip/releases/tag/26.06) 同名资产 | ✅ 一致 |
| `cpython-3.12.16+20261210-x86_64-unknown-linux-gnu-install_only.tar.gz` | `d9f25421…650122` | [python-build-standalone 20261210 `SHA256SUMS`](https://github.com/astral-sh/python-build-standalone/releases/tag/20261210) | ✅ 一致 |

完整哈希在 [`SHA256SUMS.txt`](SHA256SUMS.txt)。你自己也能验：

```bash
sha256sum 7z2606-linux-x64.tar.xz
# 应为 2b539cf067b2ad48e1baa5093dbaa8818b73542d1222a0ffde9dc5f2922ea62e
```

**为什么值得单独做一个仓库**：从随便一个网盘下到的 `7z.tar.xz`，你没法判断它有没有被塞东西。这里给了上游对照值，你可以自己核。这就是"跳过收集步骤"和"闭眼下压缩包"的区别。

---

## 这包是干什么用的

干净的 Linux x64 环境经常**同时缺两样**：

- 没有 `unzip` / `7z` —— 解不开任何压缩包
- 没有 `python3` —— 跑不了任何脚本

distroless 镜像、精简容器、刚装完的最小系统，都是这个状态。这个包把两样一起补上。

**关键一点**：包里的 `7zzs` 是**静态链接**的，连 glibc 都不依赖，扔进 distroless 也能跑。`7zz` 是动态版（依赖 glibc + libstdc++），体积小一点，普通系统用它。

| | `7zz` | `7zzs` |
|---|---|---|
| 链接方式 | 动态（glibc + libstdc++ + libgcc） | **静态，无依赖** |
| 适用 | 普通发行版 | distroless / scratch / 精简容器 |
| 体积 | 2.7 MB | 3.6 MB |

7-Zip 能解 61 种格式，除了 zip/7z/rar/tar/gz/xz/bz2/zstd，还包括 iso、dmg、msi、cpio、ext4 镜像。

---

## 快速开始

```bash
# 拿包
curl -LO https://github.com/cli-curator/archive-offline-kit/releases/latest/download/archive-offline-kit-v1.0.0.zip
unzip -q archive-offline-kit-v1.0.0.zip && cd archive-offline-kit

# 装（默认 /opt/archive-kit，命令进 /usr/local/bin）
sudo sh install.sh

# 免 root
sh install.sh $HOME/.local
```

装完就有：

```bash
7z x 某个包.zip        # 解压
7z a -t7z out.7z 目录/ # 打包
python3.12 -V          # 3.12.16
```

**如果你连 unzip 都没有**（这就有点尴尬了），直接用单独上传的两个上游文件，GNU tar 基本一定在：

```bash
curl -LO .../7z2606-linux-x64.tar.xz && tar -xJf 7z2606-linux-x64.tar.xz
./7zz x 你的文件.zip
```

---

## 包里有什么

```
archive-offline-kit/
├── install.sh              解包 + 装命令 + 跑自检
├── test_toolchain.py       自检脚本（8 项，含往返与交叉互操作）
├── SHA256SUMS.txt          两个上游文件的哈希
├── manifest.json           机器可读清单（版本/哈希/上游地址/许可）
├── THIRD-PARTY-NOTICES.md  第三方许可原文与出处
├── README.md
├── LICENSE                 MIT，只覆盖我们写的脚本和文档
└── upstream/
    ├── 7z2606-linux-x64.tar.xz
    └── cpython-3.12.16+20261210-x86_64-unknown-linux-gnu-install_only.tar.gz
```

`upstream/` 里是**原封不动的上游文件**，一个字节没改。改了就核不上哈希，这个包也就没意义了。

---

## 自检做了什么

`install.sh` 装完会自动跑 `test_toolchain.py`，8 项：

1. `7zz` 可执行，版本 26.06
2. `7zzs` 可执行（静态版）
3. `python3.12` 可执行，版本 3.12.16
4. 7z 往返：造目录 → 打包 → 解包 → 逐字节比对（含中文文件名）
5. Python `zipfile` 往返
6. **交叉互操作**：7zz 打的 zip 用 Python 读，Python 打的 zip 用 7zz 解
7. `tarfile` / `gzip` / `bz2` / `lzma` 四个标准库模块可用
8. `7zz i` 能列出格式表（说明不是残缺构建）

任何一项失败，安装脚本直接停，不留半残环境。

---

## 平台

| | 要求 |
|---|---|
| 架构 | **x86_64**（amd64）。ARM / arm64 不适用，上游有对应构建，自己下 |
| 系统 | Linux；`7zz` 需 glibc ≥ 2.16，`7zzs` 静态版**零依赖** |
| Python 部分 | glibc ≥ 2.17（实测二进制符号上限就是 2.17），内核 ≥ 3.10 |
| 不适用 | 安卓 / Termux（bionic libc）、Alpine / musl（Python 部分不兼容，但 `7zzs` 能用）、macOS、Windows |

**Alpine 那行值得单独说**：`7zzs` 是静态的，musl 系统照样跑；但 `cpython` 是 glibc 构建，Alpine 上用不了。所以 Alpine 用户只拿 7z 那一半就行。

---

## 许可（请认真看这段）

| 部分 | 许可 | 能不能商用 |
|---|---|---|
| 我们写的脚本与文档 | MIT | 可以 |
| 7-Zip（`7zz` / `7zzs`） | LGPL-2.1+，部分代码含 **unRAR 限制** | 可以，但**不能用来开发 RAR 压缩器** |
| CPython | PSF-2.0 | 可以 |

**unRAR 限制**是 7-Zip 里唯一需要注意的条款：它禁止用 7-Zip 的 RAR 解压代码去逆向 RAR 压缩算法、或做一个 RAR 压缩器。正常解压文件不受影响。

本仓库**原样再分发**上游二进制，未做任何修改。完整许可文本在 [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md)，7-Zip 的 `License.txt` 也在它自己的压缩包里。

---

## 这个仓库是怎么来的

人提出需求（"我要一个能解压的包，干净机器上能用"）→ AI 收集上游文件、核对官方哈希、写安装脚本、跑自检 → 打包发布。

**整理和验证是 AI 做的，代码不是。** 所以这里不写"作者"，只写"来源"。
