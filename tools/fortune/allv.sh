cd /home/claude/e
{ for r in "1640 1870 f1" "1870 2082 f2"; do echo "ko $r"; done
for l in en ja es; do for r in "-69 120 i1" "120 312 i2" "312 540 h0" "540 820 g1" "820 1100 g2" "1100 1370 g3" "1370 1640 g4" "1640 1870 f1" "1870 2082 f2"; do echo "$l $r"; done; done; } | xargs -P 3 -L 1 sh -c 'DARK_LANG=$0 python3 dark.py part $1 $2 v_$0_$3.mp4 2>>av.log && echo "$0 $3" >> av.done'
echo END >> av.done
