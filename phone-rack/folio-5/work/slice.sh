#!/bin/bash
set -eu
P=/Applications/BambuStudio.app/Contents/Resources/profiles/BBL
B=/Applications/BambuStudio.app/Contents/MacOS/BambuStudio
for name in "$@"; do
  "$B" --debug 2 --load-settings "work/machine.json;work/process.json" --load-filaments "work/filament.json" --orient 0 --arrange 1 --slice 0 --export-3mf "$PWD/Folio/Print/$name.3mf" "$PWD/Folio/CAD/$name.stl" >work/$name.log 2>&1 || { tail -c 1000 work/$name.log; exit 1; }
  tail -c 500 work/$name.log
done
