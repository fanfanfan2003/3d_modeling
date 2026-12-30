#!/usr/bin/env bash
# Run from any location. Blender 4.3.2, Python 3.12, dependencies in v2/requirements.txt.
set -eu
cd "$(dirname "$0")/.."
export PYTHONPATH="v2/src:src${PYTHONPATH:+:$PYTHONPATH}"
mkdir -p v2/{model,data,research,renders} work/v2
python v2/src/audit.py
python v2/src/verify_parcels.py
for year in 2017 2025; do
    export JIANGYIN_YEAR=$year
    mkdir -p "v2/renders/$year"
    python v2/src/run.py 3
    blender -b --factory-startup --python-exit-code 1 -P v2/src/studio.py -- 3 save 1920 48
    jobs=()
    if [[ ${1:-} == --render ]]; then
        jobs=(west,1280,8 yimen,1260,8 retail,1120,7 plaza,1120,7 spring,1120,7 overview,1430,6)
        if [[ $year == 2017 ]]; then
            jobs+=(station,1120,6 street,1120,6)
        else
            jobs+=(station,1280,12 street,1120,7 fudi,1240,7 park,1240,7 gate,1152,8 well,1024,7 east,1120,7 exit3,1024,7)
        fi
    fi
    blender -b "v2/model/jiangyin-$year.blend" --python-exit-code 1 -P v2/src/render.py -- "${jobs[@]}"
    for job in "${jobs[@]}"; do
        angle=${job%%,*}
        python src/finish.py "work/v2/$year/$angle.png"
        cp "work/v2/$year/$angle.jpg" "v2/renders/$year/"
    done
done
python v2/src/compare.py
if [[ ${1:-} == --render ]]; then
    for step in 0 1 2; do
        python v2/src/run.py "$step"
        blender -b --factory-startup --python-exit-code 1 -P v2/src/studio.py -- "$step" overview 980 4
        python src/finish.py "work/v2/2025/$step-overview.png"
        cp "work/v2/2025/$step-overview.jpg" v2/renders/
    done
    python v2/src/gallery.py
fi
