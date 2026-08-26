#!/bin/sh
set -eu
python -m pytest -q
python -m compileall -q zturn
