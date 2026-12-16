#!/usr/bin/env python

from setuptools import setup, Extension
from numpy import get_include as numpy_includes
from pathlib import Path
import sysconfig
import sys


BEFORE_PYTHON_315 = sys.version_info < (3, 15, 0, "final", 0)
WITH_LIMITED_API = sys.version_info >= (3, 12, 0, "final", 0) and not (
    BEFORE_PYTHON_315 and bool(sysconfig.get_config_var("Py_GIL_DISABLED"))
)


def c_sources(parent: str) -> list[str]:
    return [str(filename) for filename in Path(parent).glob("*.c")]


def c_includes(parent: str, depth: int = 1):
    return [
        parent,
        *(
            str(filename)
            for filename in Path(parent).iterdir()
            if filename.is_dir() and len(filename.parts) - 1 <= depth
        ),
    ]


PACKAGENAME = "calcos"
SOURCES = c_sources("src")
INCLUDES = c_includes("src") + [numpy_includes()]
MACROS = []
SETUPTOOLS_OPTIONS = {}

if WITH_LIMITED_API:
    MACROS.append(
        (
            "Py_LIMITED_API",
            0x030B0000  # PY_VERSION_HEX for 3.11
            if BEFORE_PYTHON_315
            else 0x030F0000,  # PY_VERSION_HEX for 3.15,
        )
    )
    SETUPTOOLS_OPTIONS["bdist_wheel"] = {
        "py_limited_api": "cp311" if BEFORE_PYTHON_315 else "cp315"
    }

setup(
    ext_modules=[
        Extension(
            PACKAGENAME + ".ccos",
            sources=SOURCES,
            include_dirs=INCLUDES,
            define_macros=MACROS,
            py_limited_api=WITH_LIMITED_API,
        ),
    ],
    options=SETUPTOOLS_OPTIONS,
)
