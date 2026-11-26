#!/bin/sh
set -eu
cd "$(dirname "$0")"

case "${1:-}" in
  assemble)
    shift
    exec python3 -m src.assembler "$@"
    ;;
  interpret)
    shift
    exec python3 -m src.interpreter "$@"
    ;;
  test)
    shift
    exec python3 -m unittest discover -s tests "$@"
    ;;
  *)
    echo 'Usage: ./run.sh {assemble|interpret|test} [arguments]' >&2
    exit 2
    ;;
esac
