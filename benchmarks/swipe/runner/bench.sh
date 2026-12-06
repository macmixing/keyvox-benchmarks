#!/bin/zsh
if [[ $# -lt 2 || $1 == --help || $1 == -h ]]; then
  echo 'usage: bench.sh <test id> <log> [VAR=value ...]'
  [[ $1 == --help || $1 == -h ]] && exit 0
  exit 2
fi

: "${BENCH_DEVICE_ID:?Set BENCH_DEVICE_ID for your benchmark phone}"
runner=${0:A:h}
work=${BENCH_ROOT:-${runner:h}/work}
test=$1
log=$2
shift 2
signing=()
result=()
[[ -n ${BENCH_DEVELOPMENT_TEAM:-} ]] && signing=("DEVELOPMENT_TEAM=$BENCH_DEVELOPMENT_TEAM")
[[ -n ${BENCH_RESULT:-} ]] && result=(-resultBundlePath "$BENCH_RESULT")

env "${@/#/TEST_RUNNER_}" xcodebuild test-without-building \
  -project "$runner/AppleKeyboardBaseline.xcodeproj" -scheme BaselineUITests \
  -destination "platform=iOS,id=$BENCH_DEVICE_ID" \
  -derivedDataPath "${BENCH_DERIVED_DATA:-$work/runner/dd}" \
  "${result[@]}" "${signing[@]}" -only-testing:"BaselineUITests/$test" > "$log" 2>&1
echo "exit $?"
echo "exit $?"
