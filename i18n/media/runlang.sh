#!/bin/zsh
# runlang.sh LANG [parts]
S=/private/tmp/claude-501/s/624193976632/scratchpad; SIM=$(cat $S/sim.id); L=$1
mkdir -p $S/raw/$L
cd $S/w/fb/Ringbox
TEST_RUNNER_RBX_DIR=$S/raw/$L TEST_RUNNER_RBX_LANG=$L TEST_RUNNER_RBX_ONLY=${2:-abcd} xcodebuild test-without-building -quiet -project Ringbox.xcodeproj -scheme Ringbox -destination "id=$SIM" -derivedDataPath $S/derived -only-testing:RingboxUITests/QuickTimerDemoTests/testWeb 2>&1 | grep -i "error\|fail" | head -5
