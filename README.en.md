# archive-offline-kit

**English** · [中文](README.md)

![Install runs the 8-check self-test automatically (real output)](docs/demo.png)

> ## ⚠️ Nothing here is written by us
>
> This is not a "project". It is the result of **collecting, verifying and packaging**.
>
> | Component | Author | Licence |
> |---|---|---|
> | **7-Zip 26.06** | Igor Pavlov | LGPL-2.1+ (parts carry the unRAR restriction) |
> | **CPython 3.12.16** | Python Software Foundation | PSF-2.0 |
> | **Linux build** | [astral-sh/python-build-standalone](https://github.com/astral-sh/python-build-standalone) | MPL-2.0 (build scripts) |
>
> We did three things: **picked them out, verified the source, packed them into one archive.** What that saves you is ten minutes of searching and downloading, not any engineering.
> Looking for "the author"? Follow the three links above. Filing an issue? Check whether it is an upstream problem first.

**The only original thing in this repository is the verification table below.**

---

## We verified the provenance (that is the entire value here)

Both files are **byte-for-byte identical** to the official upstream release — not "looks about right":

| File | SHA256 | Official upstream value | Result |
|---|---|---|---|
| `7z2606-linux-x64.tar.xz` | `2b539cf0…2ea62e` | the same-named asset on [ip7z/7zip v26.06](https://github.com/ip7z/7zip/releases/tag/26.06) | ✅ match |
| `cpython-3.12.16+20261210-x86_64-unknown-linux-gnu-install_only.tar.gz` | `d9f25421…650122` | [python-build-standalone 20261210 `SHA256SUMS`](https://github.com/astral-sh/python-build-standalone/releases/tag/20261210) | ✅ match |

Full hashes in [`SHA256SUMS.txt`](SHA256SUMS.txt). You can verify them yourself:

```bash
sha256sum 7z2606-linux-x64.tar.xz
# expect 2b539cf067b2ad48e1baa5093dbaa8818b73542d1222a0ffde9dc5f2922ea62e
```

**Why this deserves its own repository**: a `7z.tar.xz` you pulled from some file host gives you no way to tell whether something was slipped into it. Here you get the upstream reference value and can check it yourself. That is the difference between "skipping the collection step" and "unzipping blind".

---

## What it is for

A clean Linux x64 environment is usually **missing two things at once**:

- no `unzip` / `7z` — nothing can be extracted
- no `python3` — no script can run

Distroless images, slim containers, freshly installed minimal systems — all in that state. This kit supplies both.

**The key detail**: `7zzs` is **statically linked**, not even glibc-dependent, so it runs inside distroless. `7zz` is the dynamic build (glibc + libstdc++), smaller, for ordinary systems.

| | `7zz` | `7zzs` |
|---|---|---|
| Linking | dynamic (glibc + libstdc++ + libgcc) | **static, zero dependencies** |
| Fits | ordinary distributions | distroless / scratch / slim containers |
| Size | 2.7 MB | 3.6 MB |

7-Zip reads 61 formats — beyond zip/7z/rar/tar/gz/xz/bz2/zstd that includes iso, dmg, msi, cpio and ext4 images.

---

## Quick start

```bash
# fetch
curl -LO https://github.com/cli-curator/archive-offline-kit/releases/latest/download/archive-offline-kit-v1.0.0.zip
unzip -q archive-offline-kit-v1.0.0.zip && cd archive-offline-kit

# install (defaults to /opt/archive-kit, commands into /usr/local/bin)
sudo sh install.sh

# no root
sh install.sh $HOME/.local
```

Afterwards you have:

```bash
7z x some-archive.zip          # extract
7z a -t7z out.7z directory/    # pack
python3.12 -V                  # 3.12.16
```

**If you do not even have `unzip`** (awkward, but it happens), use the two upstream files uploaded separately — GNU tar is almost always present:

```bash
curl -LO .../7z2606-linux-x64.tar.xz && tar -xJf 7z2606-linux-x64.tar.xz
./7zz x your-file.zip
```

---

## What is inside

```
archive-offline-kit/
├── install.sh              unpack + install commands + run self-test
├── test_toolchain.py       self-test (8 checks, including round-trips and cross-interop)
├── SHA256SUMS.txt          hashes of the two upstream files
├── manifest.json           machine-readable manifest (version/hash/upstream URL/licence)
├── THIRD-PARTY-NOTICES.md  third-party licence texts and sources
├── README.md               Chinese
├── README.en.md            English (this file)
├── LICENSE                 MIT, covering only our scripts and documentation
└── upstream/
    ├── 7z2606-linux-x64.tar.xz
    └── cpython-3.12.16+20261210-x86_64-unknown-linux-gnu-install_only.tar.gz
```

`upstream/` holds **untouched upstream files**, not one byte changed. Change them and the hashes stop matching, at which point this package means nothing.

---

## What the self-test does

`install.sh` runs `test_toolchain.py` automatically after installing — 8 checks:

1. `7zz` executes, version 26.06
2. `7zzs` executes (static build)
3. `python3.12` executes, version 3.12.16
4. 7z round-trip: create a tree → pack → unpack → byte-compare (including non-ASCII filenames)
5. Python `zipfile` round-trip
6. **Cross-interoperability**: a zip written by 7zz is read by Python, a zip written by Python is extracted by 7zz
7. `tarfile` / `gzip` / `bz2` / `lzma` all importable
8. `7zz i` lists the format table (proof it is not a stripped-down build)

Any failure stops the installer immediately — no half-installed environment left behind.

---

## Platform

| | Requirement |
|---|---|
| Architecture | **x86_64** (amd64). ARM / arm64 not supported — upstream publishes those builds, fetch them yourself |
| OS | Linux; `7zz` needs glibc ≥ 2.16, `7zzs` static needs **nothing** |
| Python part | glibc ≥ 2.17 (the binary's symbol ceiling measures at exactly 2.17), kernel ≥ 3.10 |
| Not supported | Android / Termux (bionic libc), Alpine / musl (Python half is incompatible, `7zzs` works), macOS, Windows |

**The Alpine row deserves its own sentence**: `7zzs` is static, so it runs fine on musl; but `cpython` is a glibc build and will not run on Alpine. Alpine users should take only the 7-Zip half.

---

## Licence (please read this part)

| Part | Licence | Commercial use |
|---|---|---|
| Our scripts and documentation | MIT | yes |
| 7-Zip (`7zz` / `7zzs`) | LGPL-2.1+, parts carry the **unRAR restriction** | yes, but **not to build a RAR compressor** |
| CPython | PSF-2.0 | yes |

**The unRAR restriction** is the one clause worth understanding: it forbids using 7-Zip's RAR decompression code to reverse-engineer the RAR compression algorithm or to build a RAR compressor. Ordinary extraction is unaffected.

This repository **redistributes upstream binaries verbatim**, unmodified. Full licence texts are in [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md); 7-Zip's `License.txt` also travels inside its own archive.

---

## How this repository came about

A human stated the need ("I want something that can extract archives on a clean machine") → an AI collected the upstream files, verified the official hashes, wrote the installer, ran the self-test → packaged and published.

**The curation and verification were done by an AI; the code was not.** That is why there is no "author" here, only "sources".
