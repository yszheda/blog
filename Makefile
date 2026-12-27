.PHONY: html serve clean publish preview check
OUTPUT ?= output
KATEX = node_modules/katex/dist

html: $(KATEX)/katex.min.js
	pelican content -s $(CONFIG) -o $(OUTPUT)
	python legacy_redirects.py $(OUTPUT)
	python legacy_images.py $(OUTPUT)
	mkdir -p $(OUTPUT)/theme/katex
	cp -R $(KATEX)/fonts $(KATEX)/katex.min.css node_modules/katex/LICENSE $(OUTPUT)/theme/katex/
	pygmentize -S github-dark -f html -a .highlight > $(OUTPUT)/theme/highlight.css

CONFIG = pelicanconf.py
publish: CONFIG = publishconf.py
publish: html

$(KATEX)/katex.min.js: package-lock.json
	npm ci --ignore-scripts

serve preview: html
	python -m http.server 8000 --bind 127.0.0.1 --directory $(OUTPUT)

check: html
	python check_site.py $(OUTPUT)

clean:
	rm -rf output
