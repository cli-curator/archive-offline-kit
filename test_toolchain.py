#!/usr/bin/env python3
"""archive-offline-kit 自检：8 项，装完就能跑。

用法： python3.12 test_toolchain.py [安装前缀，默认 /opt/archive-kit]

任何一项失败退出码为 1。不联网、不写安装目录以外的位置。
"""
import os
import shutil
import subprocess
import sys
import tempfile
import zipfile

PREFIX = sys.argv[1] if len(sys.argv) > 1 else "/opt/archive-kit"
BIN = os.path.join(PREFIX, "bin")
SEVEN = os.path.join(PREFIX, "7z", "7zz")
SEVENS = os.path.join(PREFIX, "7z", "7zzs")
PY = os.path.join(PREFIX, "python", "python", "bin", "python3.12")

passed, failed = 0, 0


def check(name, fn):
    global passed, failed
    try:
        detail = fn() or ""
        print(f"  [ok] {name}" + (f"  {detail}" if detail else ""))
        passed += 1
    except Exception as e:
        print(f"  [FAIL] {name}: {e}")
        failed += 1


def run(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120, **kw)


def t_7zz():
    if not os.path.exists(SEVEN):
        raise FileNotFoundError(SEVEN)
    r = run([SEVEN])
    out = (r.stdout or "") + (r.stderr or "")
    if "26.06" not in out:
        raise AssertionError(f"版本不是 26.06: {out[:120]}")
    return "26.06"


def t_7zzs():
    if not os.path.exists(SEVENS):
        raise FileNotFoundError(SEVENS)
    r = run([SEVENS])
    out = (r.stdout or "") + (r.stderr or "")
    if "26.06" not in out:
        raise AssertionError("静态版无法运行")
    # 静态版应当不依赖任何动态库
    if shutil.which("ldd"):
        d = run(["ldd", SEVENS])
        if "not a dynamic executable" not in ((d.stdout or "") + (d.stderr or "")):
            raise AssertionError("7zzs 竟然是动态链接，可能装错了包")
    return "静态"


def t_python():
    if not os.path.exists(PY):
        raise FileNotFoundError(PY)
    r = run([PY, "-c", "import sys; print('%d.%d.%d' % sys.version_info[:3])"])
    if r.returncode != 0:
        raise AssertionError(r.stderr[:200])
    ver = r.stdout.strip()
    if not ver.startswith("3.12."):
        raise AssertionError(f"版本不对: {ver}")
    return ver


def _mk_src(root):
    os.makedirs(os.path.join(root, "子目录"), exist_ok=True)
    with open(os.path.join(root, "中文 文件名.txt"), "w", encoding="utf-8") as f:
        f.write("archive-offline-kit self test\n")
    with open(os.path.join(root, "子目录", "blob.bin"), "wb") as f:
        f.write(os.urandom(200_000))


def _tree_digest(root):
    import hashlib

    h = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames.sort()
        for name in sorted(filenames):
            p = os.path.join(dirpath, name)
            h.update(os.path.relpath(p, root).encode())
            with open(p, "rb") as f:
                h.update(f.read())
    return h.hexdigest()


def t_7z_roundtrip():
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "src")
        _mk_src(src)
        before = _tree_digest(src)
        arc = os.path.join(tmp, "pack.7z")
        r = run([SEVEN, "a", "-bso0", "-bsp0", arc, src])
        if r.returncode != 0:
            raise AssertionError(r.stderr[:200])
        out = os.path.join(tmp, "out")
        r = run([SEVEN, "x", "-bso0", "-bsp0", f"-o{out}", arc])
        if r.returncode != 0:
            raise AssertionError(r.stderr[:200])
        if _tree_digest(os.path.join(out, "src")) != before:
            raise AssertionError("解出来的内容与原目录不一致")
        return "含中文名，逐字节一致"


def t_py_zip_roundtrip():
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "src")
        _mk_src(src)
        before = _tree_digest(src)
        arc = os.path.join(tmp, "py.zip")
        with zipfile.ZipFile(arc, "w", zipfile.ZIP_DEFLATED) as z:
            for dp, _, fs in os.walk(src):
                for f in fs:
                    p = os.path.join(dp, f)
                    z.write(p, os.path.relpath(p, src))
        out = os.path.join(tmp, "out")
        with zipfile.ZipFile(arc) as z:
            z.extractall(out)
        if _tree_digest(out) != before:
            raise AssertionError("zipfile 往返内容不一致")
        return "zipfile 往返一致"


def t_cross_interop():
    """7zz 打的 zip 用 Python 读；Python 打的 zip 用 7zz 解。"""
    with tempfile.TemporaryDirectory() as tmp:
        src = os.path.join(tmp, "src")
        _mk_src(src)

        # A: 7zz 写 zip → Python 读
        a = os.path.join(tmp, "a.zip")
        r = run([SEVEN, "a", "-tzip", "-bso0", "-bsp0", a, src])
        if r.returncode != 0:
            raise AssertionError("7zz 打 zip 失败")
        with zipfile.ZipFile(a) as z:
            names = z.namelist()
        if not any("中文" in n for n in names):
            raise AssertionError("Python 读不到中文文件名")

        # B: Python 写 zip → 7zz 解
        b = os.path.join(tmp, "b.zip")
        with zipfile.ZipFile(b, "w", zipfile.ZIP_DEFLATED) as z:
            for dp, _, fs in os.walk(src):
                for f in fs:
                    p = os.path.join(dp, f)
                    z.write(p, os.path.relpath(p, src))
        out = os.path.join(tmp, "outb")
        r = run([SEVEN, "x", "-bso0", "-bsp0", f"-o{out}", b])
        if r.returncode != 0:
            raise AssertionError("7zz 解 Python 的 zip 失败")
        if _tree_digest(out) != _tree_digest(src):
            raise AssertionError("交叉解包内容不一致")
        return "双向都通"


def t_stdlib():
    code = "import tarfile,gzip,bz2,lzma,zipfile,shutil,hashlib,pathlib;print('ok')"
    r = run([PY, "-c", code])
    if r.returncode != 0:
        raise AssertionError(r.stderr[:200])
    return "tarfile/gzip/bz2/lzma/zipfile 可用"


def t_formats():
    """只数 Formats: 段里的格式行，别把 codecs / hashers 也算进来。"""
    r = run([SEVEN, "i"])
    out = (r.stdout or "") + (r.stderr or "")
    lines = out.splitlines()
    try:
        start = next(i for i, l in enumerate(lines) if l.strip() == "Formats:")
    except StopIteration:
        raise AssertionError("输出里没有 Formats: 段，可能是残缺构建")
    n = 0
    for line in lines[start + 1:]:
        if not line.strip():
            break
        if line.startswith("   ") and len(line.split()) >= 2:
            n += 1
    if n < 40:
        raise AssertionError(f"格式表只有 {n} 行，可能是残缺构建")
    return f"{n} 种格式"


print(f"自检 archive-offline-kit @ {PREFIX}")
check("7zz 可执行", t_7zz)
check("7zzs 静态版可执行", t_7zzs)
check("python3.12 可执行", t_python)
check("7z 往返（含中文文件名）", t_7z_roundtrip)
check("Python zipfile 往返", t_py_zip_roundtrip)
check("交叉互操作（7zz ↔ Python）", t_cross_interop)
check("标准库压缩模块", t_stdlib)
check("7z 格式表完整", t_formats)

print(f"\n{passed} 项通过，{failed} 项失败")
sys.exit(1 if failed else 0)
