cd /home/claude/oacdp && LC_ALL=C.UTF-8 bundle exec jekyll build --config _config.yml,/home/claude/work/_config.demo.yml 2>&1 | grep -v "^\s*from" | tail -5
