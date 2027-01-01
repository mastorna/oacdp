cd /home/claude/work; printf '%s\n' "$@" | xargs -P 4 -n 2 v4/bin/python assign63.py | cut -c1-260; printf '%s\n' "$@" | xargs -P 4 -n 2 v4/bin/python v63b.py
