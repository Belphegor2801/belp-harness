"""
slowtest - Root shortcut package for Belp Harness Slowtest Subsystem.
Delegates to agy.slowtest.
"""

import os
import sys

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from agy.slowtest import *
