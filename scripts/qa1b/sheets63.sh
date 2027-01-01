ls drawings-before-qa1b/pdf-*.json | sed 's/.*pdf-//;s/\.json//;s/^0*//' | xargs -P 4 -n 6 v4/bin/python v63b.py
