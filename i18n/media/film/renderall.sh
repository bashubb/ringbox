#!/bin/zsh
cd "$(dirname "$0")"
export NODE_PATH=/Users/hubert/Documents/MotionLab-Full-Visual-EN/node_modules
mkdir -p out
render() { LANG_CODE=$1 node render-web.js out/$1-$2.mp4 $3 $4 $5 > out/$1-$2.log 2>&1; }
i=0
for l in de es fr it ja ko pl pt-BR; do
  render $l wide 1920 1080 23 &
  render $l tall 720 1280 23 &
  i=$((i+1)); [ $((i % 2)) -eq 0 ] && wait
done
wait
