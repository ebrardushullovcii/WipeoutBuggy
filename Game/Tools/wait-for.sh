#!/bin/bash
# Wait for a job to report success or failure in a text log.
#
#   bash Game/Tools/wait-for.sh 'ALL GOOD' "$log"                until a line matches
#   bash Game/Tools/wait-for.sh -f 'FAILED|error C' 'DONE' "$build_log" "$test_log"  stop on failure
#   bash Game/Tools/wait-for.sh -p "$!" 'DONE' "$log"                      the job's process: when it's gone and never said done, the wait ends too
#   bash Game/Tools/wait-for.sh -N -q 300 -t 1800 -n 30 'DONE' "$log"       up to six files
#
#   -f words   a line with these means the job failed
#   -p number  the job's process, as this shell knows it: $! right after you started it from bash, not a number from PowerShell
#   -N         only count lines written from now on. Without it an old log answers right away, so prefer a new log for each run
#   -q seconds give up when no file has grown for this long
#   -t seconds give up after this long. 6900 if you say nothing, so the wait ends by itself before a two hour limit cuts it off without a word
#   -n lines   how many of the last lines to show at the end, 15 if you say nothing
#   -i seconds how often to look, 2 if you say nothing
#
# The words are patterns like in grep -E. It ends with: 0 done, 1 failed, 2 time is up, 3 the job is gone and never said done, 4 nothing new for too long.
# Start it in the background and let its end wake you up, instead of looking again every few minutes.
# Only match complete lines. With -p, the job's exit also ends its last line.
# An initial grep handles large logs. Then read appended text, reopening on replacement or detected truncation.
# An in-place rewrite that already grew past the old offset can be missed. Prefer a fresh log.
usage() { sed -n '2,21p' "$0" | cut -c3-; exit 64; }
fail= pid= fresh= quiet=0 limit=6900 show=15 every=2
while getopts 'f:p:Nq:t:n:i:h' o; do
  case $o in f) fail=$OPTARG;; p) pid=$OPTARG;; N) fresh=1;; q) quiet=$OPTARG;; t) limit=$OPTARG;; n) show=$OPTARG;; i) every=$OPTARG;; *) usage;; esac
done
shift $((OPTIND - 1)); [ $# -ge 2 ] || usage
good=$1; shift
[ -n "$good" ] && [ $# -gt 0 ] && [ $# -le 6 ] || usage
for n in "$quiet" "$limit" "$show" "$every" ${pid:+"$pid"}; do case $n in ''|*[!0-9]*|0?*) usage;; esac; done
[ "$every" -gt 0 ] && [ "$limit" -gt 0 ] && [ "${pid:-1}" -gt 0 ] || usage
for n in "$good" ${fail:+"$fail"}; do [[ x =~ $n ]]; [ $? -eq 2 ] && { echo "wait-for: not a pattern: $n"; exit 64; }; done
files=("$@"); open=(); rest=(); top=(); partial=(); discard=(); at=(); last=(); kept=0; hit= where= said=
LC_ALL=C; export LC_ALL   # lengths are counted in bytes, to know how far into a file we are
# Newer versions of bash take everything new in one go. Older ones read it line by line.
bulk=; type mapfile >/dev/null 2>&1 && bulk=1
# Sleeps without starting a program: reads from a pipe nobody writes to.
tmp=$(mktemp -d "${TMPDIR:-/tmp}/wait-for.XXXXXXXX") || exit 1
trap 'rm -f "$tmp/pipe" "$tmp/seen" "$tmp/end"; rmdir "$tmp"' EXIT
trap 'exit 130' INT
trap 'exit 143' TERM
nap=; pipe=$tmp/pipe
if mkfifo "$pipe" 2>/dev/null && exec 9<>"$pipe"; then nap=1; fi; rm -f "$pipe"
rest_a_bit() { if [ -n "$nap" ]; then read -r -t "$1" -u 9; else sleep "$1"; fi; }
# Two ways to notice, without starting a program, that a file isn't the one we were reading anymore:
# the name now leads to another file than the open one, or the file changed after our last look and still gave us nothing new.
same=; if exec 8<"$0"; then [ "$0" -ef /dev/fd/8 ] && same=1; exec 8<&-; fi
seen=$tmp/seen; : > "$seen"

keep() { [ "$show" -gt 0 ] && { last[$((kept % show))]=$1; kept=$((kept + 1)); }; }
# Looks at one line. The first line that says failed or done wins, in the order they were written.
look() {
  if [ -n "$fail" ] && [[ $1 =~ $fail ]]; then hit=failed; said=$1; return 0; fi
  if [[ $1 =~ $good ]]; then hit=done; said=$1; return 0; fi
  return 1
}
# Opens file number $1 on a number of its own: 3 to 8 for the files, 9 for the pipe, because bash keeps the numbers from 10 for itself.
# Read exactly the size we measured, leaving any concurrent append for the next pass.
start_on() {
  local i=$1 f=${files[$1]} fd=$((3 + $1)) first= found size
  eval "exec $fd<\"\$f\"" || return 1
  size=$(wc -c < "$f") || return 1
  at[$i]=$((size + 0))
  open[$i]=1; rest[$i]=; partial[$i]=; discard[$i]=
  IFS= read -r first < "$f" || partial[$i]=1
  top[$i]=$first
  [ "${at[$i]}" -gt 0 ] || return 0
  if [ "$2" = skip ]; then
    # read succeeds only if the last byte of the skipped text is a newline.
    head -c "$size" <&"$fd" | tail -c 1 | read -r || discard[$i]=1
    return
  fi
  grew=1
  # Add a newline so sed's last record is exactly the unfinished suffix (empty after a newline).
  # Save it for the next read and only pass complete lines to grep.
  found=$({ head -c "$size" <&"$fd"; printf '\n'; } | sed -e "\$w $tmp/end" -e '$d' -e $'s/\r$//' |
    grep -a -n -m1 -E -e "$good" ${fail:+-e "$fail"})
  if [ -n "$found" ]; then
    where=$f
    look "${found#*:}"
  else
    IFS= read -r first < "$tmp/end"; rest[$i]=$first
  fi
}
# Join before stripping CR, since the CR and LF may arrive in separate writes.
finish_line() {
  if [ -n "${discard[$1]}" ]; then discard[$1]=; return 1; fi
  local line=${rest[$1]}$2
  rest[$1]=; line=${line%$'\r'}; keep "$line"
  if look "$line"; then where=${files[$1]}; return 0; fi
  return 1
}
read_new() {
  local i=$1 f=${files[$1]} fd=$((3 + $1)) line= first= got= size
  [ -f "$f" ] || { [ -n "${open[$i]}" ] && eval "exec $fd<&-"; open[$i]=; return; }
  if [ -n "${open[$i]}" ]; then
    local unfinished=
    IFS= read -r first < "$f" || unfinished=1
    # Completing a previously unfinished first line is an append. With -N, never replay its old prefix.
    if [ -n "${partial[$i]}" ] && [[ $first == "${top[$i]}"* ]]; then
      top[$i]=$first; partial[$i]=$unfinished
    fi
    if [ "$first" != "${top[$i]}" ] || { [ -n "$same" ] && ! [ "$f" -ef /dev/fd/$fd ]; }; then
      eval "exec $fd<&-"; open[$i]=
    fi
  fi
  if [ -z "${open[$i]}" ]; then
    if [ -n "$fresh" ] && [ -z "$started" ]; then start_on "$i" skip; else start_on "$i" search; fi
    return
  fi
  if [ -n "$bulk" ]; then
    mapfile -u $fd new
    for line in "${new[@]}"; do
      got=1; at[$i]=$((at[$i] + ${#line}))
      case $line in *$'\n') line=${line%$'\n'};; *) break;; esac   # only the last one can be unfinished
      grew=1
      if finish_line "$i" "$line"; then new=(); return; fi
      line=
    done
    new=()
  else
    while IFS= read -r -u $fd line; do
      got=1; at[$i]=$((at[$i] + ${#line} + 1))
      grew=1
      if finish_line "$i" "$line"; then return; fi
    done
    [ -n "$line" ] && { got=1; at[$i]=$((at[$i] + ${#line})); }
  fi
  # Changed since our last look, and still nothing new for us? Then one program measures it. Shorter than what we've read means it was written again.
  if [ -z "$got" ] && [ "$f" -nt "$seen" ]; then
    size=$(wc -c < "$f" 2>/dev/null); size=$((${size//[!0-9]/} + 0))
    if [ "$size" -lt "${at[$i]}" ]; then eval "exec $fd<&-"; open[$i]=; start_on "$i" search; return; fi
  fi
  # EOF while the job is running isn't a line ending.
  if [ -n "$line" ]; then
    [ -n "${discard[$i]}" ] || rest[$i]=${rest[$i]}$line
    grew=1
  fi
}
all() { local i; for i in "${!files[@]}"; do read_new "$i"; [ -n "$hit" ] && return; done; : > "$seen"; }

started=; grew=; all; started=1; t0=$SECONDS; moved=$SECONDS
while [ -z "$hit" ]; do
  grew=; all; [ -n "$hit" ] && break
  [ -n "$grew" ] && moved=$SECONDS
  if [ -n "$pid" ] && ! kill -0 "$pid" 2>/dev/null; then
    # It may have written its last line just now: look once more. Without -N also at everything from the top, in case a file was written again.
    rest_a_bit 1; all
    if [ -z "$hit" ] && [ -z "$fresh" ]; then
      for i in "${!files[@]}"; do [ -n "${open[$i]}" ] && eval "exec $((3 + i))<&-"; open[$i]=; done
      all
    fi
    if [ -z "$hit" ]; then
      for i in "${!files[@]}"; do
        [ -n "${open[$i]}" ] && [ -n "${rest[$i]}" ] && finish_line "$i" '' && break
      done
    fi
    [ -n "$hit" ] || hit=gone; break
  fi
  if [ $((SECONDS - t0)) -ge "$limit" ]; then hit=late; break; fi
  if [ "$quiet" -gt 0 ] && [ $((SECONDS - moved)) -ge "$quiet" ]; then hit=quiet; break; fi
  delay=$every
  left=$((limit - (SECONDS - t0)))
  (( left < delay )) && delay=$left
  left=$((quiet - (SECONDS - moved)))
  (( quiet && left < delay )) && delay=$left
  (( delay > 0 )) && rest_a_bit "$delay"
done
if [ "$kept" -gt 0 ]; then
  i=$((kept > show ? kept - show : 0)); while [ "$i" -lt "$kept" ]; do printf '%s\n' "${last[$((i % show))]}"; i=$((i + 1)); done
elif [ -n "$where" ] && [ "$show" -gt 0 ]; then printf '%s\n' "$(tail -n "$show" -- "$where")"
fi
took=$((SECONDS - t0))
case $hit in
  done)   echo "wait-for: done after $took s, $where said: ${said:0:200}"; exit 0;;
  failed) echo "wait-for: FAILED after $took s, $where said: ${said:0:200}"; exit 1;;
  late)   echo "wait-for: still not done after $took s. Look at the job itself before you wait again."; exit 2;;
  gone)   echo "wait-for: the job (process $pid) is gone after $took s and never said it was done. It crashed, was stopped, or isn't a process this shell can see."; exit 3;;
  quiet)  echo "wait-for: nothing new for $((SECONDS - moved)) s. Check the job and its log."; exit 4;;
esac
