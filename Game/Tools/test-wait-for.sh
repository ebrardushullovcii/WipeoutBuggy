#!/bin/bash
# Run with bash Game/Tools/test-wait-for.sh. Every wait has a short upper bound.
WF=$(cd "$(dirname "$0")" && pwd)/wait-for.sh
D=$(mktemp -d) || exit 1
trap 'wait; rm -rf -- "$D"' EXIT
cd "$D" || exit 1
pass=0; bad=0
t() {
  local name=$1 want=$2 out rc
  shift 2
  out=$(bash "$WF" -t 12 "$@" 2>&1); rc=$?
  if [ "$rc" = "$want" ]; then
    pass=$((pass+1)); echo "ok   $name"
  else
    bad=$((bad+1)); echo "FAIL $name: exit $rc (want $want)"; echo "$out"
  fi
}
: > a.log; (sleep 3; echo "step 1"; echo "ALL GOOD") >> a.log &
t "done marker appears after 3 s" 0 'ALL GOOD' a.log
: > b.log; (sleep 2; echo "x.cpp(3): error C2065: nope" >> b.log; echo DONE >> b.log) &
t "fail line ends the wait at once" 1 -f 'error C[0-9]+|FAILED' 'DONE' b.log
: > c.log; (sleep 1; printf 'step 1\nlast step\nstopped' >> c.log) & p=$!
out=$(bash "$WF" -t 12 -n 2 -p "$p" DONE c.log); rc=$?
if [ "$rc" = 3 ] && [ "$(printf '%s\n' "$out" | head -2)" = $'last step\nstopped' ]; then
  pass=$((pass+1)); echo "ok   job gone, shows the last 2 lines"
else
  bad=$((bad+1)); echo "FAIL job gone, exit $rc: $out"
fi
: > c2.log; (sleep 2; echo DONE >> c2.log) & p=$!
t "job ends right after saying done" 0 -p $p 'DONE' c2.log
: > d.log
t "time is up" 2 -t 3 'DONE' d.log
: > e.log; (sleep 1; echo working >> e.log) &
t "nothing new for 3 s" 4 -q 3 'DONE' e.log
echo "DONE (yesterday)" > f.log
t "old log, no -N: answers at once" 0 'DONE' f.log
(sleep 3; echo "DONE (today)" >> f.log) &
t "old log, -N: waits for a new line" 0 -N 'DONE' f.log
printf 'run 1 line one\nrun 1 line two\nrun 1 line three\nrun 1 line four\n' > g.log; (sleep 3; printf 'run 2\nDONE\n' > g.log) &
t "file written again from the top" 0 -N 'DONE' g.log
: > h.log; (sleep 2; printf 'exit 0' >> h.log) & p=$!
t "last line has no line end when job exits" 0 -N -p "$p" '^exit 0$' h.log
: > i.log; (sleep 2; printf 'MENU: ALL GOOD\r\n' >> i.log) &
t "Windows line ends" 0 'ALL GOOD$' i.log
rm -f j.log; (sleep 3; echo DONE > j.log) &
t "file appears later" 0 'DONE' j.log
: > k1.log; : > k2.log; (sleep 2; echo DONE >> k2.log) &
t "two files" 0 'DONE' k1.log k2.log
t "bad pattern is refused" 64 'DONE(' k1.log
t "no file is refused" 64 'DONE'
t "-t wants a number" 64 -t soon 'DONE' k1.log
printf 'DONE\nFAILED later\n' > l.log
t "done written before failed" 0 -f FAILED DONE l.log
printf 'FAILED first\nDONE\n' > m.log
t "failed written before done" 1 -f FAILED DONE m.log
awk 'BEGIN{for(i=0;i<200000;i++) print "[2026.12.25-08.00.00:000][  0]LogTemp: Display: line number " i " of a long Unreal log"; print "MENU: ALL GOOD"}' > big.log
t "200,000 lines already there" 0 'ALL GOOD' big.log
t "200,000 old lines with -N, word comes later" 2 -N -t 2 'ALL GOOD' big.log
(sleep 2; for k in 1 2 3; do echo "burst $k"; done >> big.log; echo "MENU: ALL GOOD again" >> big.log) &
t "200,000 old lines with -N, then new ones" 0 -N 'ALL GOOD' big.log
printf 'FAILED (yesterday)\n' > o.log; sleep 2 & p=$!
t "old FAILED with -N, job gone" 3 -N -f FAILED -p $p DONE o.log
printf -- '-- end of run --\n' > q.log
t "pattern that starts with a dash" 0 -- '-- end of run' q.log
echo first > r.log; (sleep 2; rm -f r.log; sleep 1; echo first > r.log; echo DONE >> r.log) &
t "file deleted and made again with the same first line" 0 -N -t 8 'DONE' r.log
echo first > s.log; (sleep 3; rm -f s.log; echo first > s.log; echo DONE >> s.log) &
t "file replaced between two looks, same first line" 0 -N -t 8 'DONE' s.log
printf 'first\nold line one\nold line two\nold line three\n' > u.log; (sleep 3; printf 'first\nDONE\n' > u.log) &
t "file written again in place, shorter, same first line" 0 -N -t 8 'DONE' u.log
printf 'first\nDONE (yesterday)\n' > v.log; (sleep 2; touch v.log; sleep 2; touch v.log) &
t "old DONE stays old when the file is only touched" 2 -N -t 6 'DONE' v.log
: > w.log; (for k in 1 2 3 4; do sleep 1; echo "round $k" >> w.log; done; echo "ALL GOOD" >> w.log) &
t "lines keep coming, the word comes last" 0 -q 5 'ALL GOOD' w.log
printf 'one\ntwo\nthree\nDONE\n' > n.log
out=$(bash "$WF" -t 3 -n 2 DONE n.log); [ "$(echo "$out" | head -2 | tr '\n' ' ')" = "three DONE " ] && { pass=$((pass+1)); echo "ok   shows the last 2 lines"; } || { bad=$((bad+1)); echo "FAIL last lines: $out"; }

printf 'first\nDONE\r\n' > 'spaced log'
t "initial Windows line ends" 0 'DONE$' 'spaced log'
printf 'first\nDO' > split.log; (sleep 2; printf 'NE\n' >> split.log) &
t "split across initial and later reads" 0 '^DONE$' split.log
printf 'PASS' > prefix.log; (sleep 2; printf ' WITH ERRORS\n' >> prefix.log) & p=$!
t "initial PASS is only a prefix" 1 -i 1 -p "$p" -f '^PASS WITH ERRORS$' '^PASS$' prefix.log
: > appended.log; (sleep 1; printf PASS; sleep 2; printf ' WITH ERRORS\n') >> appended.log &
t "appended PASS is only a prefix" 1 -i 1 -f '^PASS WITH ERRORS$' '^PASS$' appended.log
printf 'PASS' > pending.log
t "no process exit or newline, no match" 2 -t 2 '^PASS$' pending.log
sleep 1 & p=$!
t "initial PASS becomes final at process exit" 0 -p "$p" '^PASS$' pending.log
printf 'PASS\n' > complete.log
t "complete PASS matches without a process" 0 '^PASS$' complete.log
printf 'PASS\r' > crlf.log; (sleep 2; printf '\n' >> crlf.log) &
t "CR and LF arrive separately" 0 -i 1 '^PASS$' crlf.log
t "six files" 0 DONE a1 a2 a3 a4 a5 'spaced log'
t "seven files refused" 64 DONE a1 a2 a3 a4 a5 a6 a7
t "bad failure expression" 64 -f '(' DONE d.log
t "unbounded timeout refused" 64 -t 0 DONE d.log
t "invalid pid refused" 64 -p 0 DONE d.log
printf 'working\nFAILED\nDONE\n' > -dash
t "file starting with dash" 1 -f FAILED DONE -dash
printf 'DONE' > unfinished.log; (sleep 1; echo ' yesterday' >> unfinished.log) &
t "old partial first line stays old" 2 -N -t 3 DONE unfinished.log
printf 'NOT ' > continuation.log; (sleep 1; printf 'PASS\nFAILED\n' >> continuation.log) &
t "-N skips the rest of an old line and matches the next one" 1 -N -f '^FAILED$' '^PASS$' continuation.log
echo "passed $pass, failed $bad"
[ "$bad" = 0 ]
