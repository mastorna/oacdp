ls drawings-before-qa1b/pdf-*.json | sed 's/.*pdf-//;s/\.json//' | xargs -P 4 -n 4 v4/bin/python leaders63.py
