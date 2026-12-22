cd "$(dirname "$0")"
printf '%s\n' 1_hook 2_cock 3_jet 4_flash 5_stun 6_regrow | xargs -P 2 -I{} sh -c 'n={}; timeout 1500 python3 shrimp.py ${n#*_} $PWD/preview_$n.png 60 40 2>&1 | grep -E "Error|line [0-9]+, in"'
python3 grade.py preview_?_*[a-z].png; ls preview*
