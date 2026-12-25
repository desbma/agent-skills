all: review-auto-loop-light.svg review-auto-loop-dark.svg

%-light.svg: %.dot
	dot -Gbgcolor=transparent -Tsvg $< -o $@

%-dark.svg: %-light.svg ../dot-diagrams/svg-dark
	../dot-diagrams/svg-dark $< $@
