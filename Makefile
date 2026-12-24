.PHONY: html serve clean publish deploy preview check
KATEX = node_modules/katex/dist

html: $(KATEX)/katex.min.js
	pelican content -s $(CONFIG) -o output
	mkdir -p output/theme/katex
	cp -R $(KATEX)/fonts $(KATEX)/katex.min.css node_modules/katex/LICENSE output/theme/katex/
	pygmentize -S github-dark -f html -a .highlight > output/theme/highlight.css

CONFIG = pelicanconf.py
publish: CONFIG = publishconf.py
publish: html

$(KATEX)/katex.min.js: package-lock.json
	npm ci --ignore-scripts

serve preview: html
	python -m http.server 8000 --bind 127.0.0.1 --directory output

check: html
	python check_site.py

clean:
	rm -rf output

deploy: publish
	ghp-import -n -p -f output
