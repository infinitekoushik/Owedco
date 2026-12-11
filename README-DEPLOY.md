# Owedco update: what changed and how to deploy

## FIX FIRST: three guides were in the wrong folder
These files were at the site root but every link, canonical and sitemap entry points to /blog/...:
- california-rd-tax-credit.html
- how-to-calculate-rd-tax-credit.html
- rd-tax-credit-four-part-test.html

Result: the canonical URLs for your four-part-test and calculation guides were pages that did not exist. Those are two of your top query clusters.

In the GitHub web UI: open each file, click the pencil icon, change the filename to `blog/<same-name>.html` and commit. Or upload this folder's `blog/` versions and delete the three root files. `_redirects` already 301s the old root URLs.

## New files
- blog/rd-credit-documentation-checklist.html
- blog/qualified-research-expenses-examples.html
- blog/amended-return-r-d-tax-credit.html
- methodology.html
- rd-credit-client-screening-checklist.html
- embed-calculator.html
- embed/calculator.html (the widget, noindex)

## Changed files
- _redirects (3 new 301s), _headers (allows embedding /embed/*), sitemap.xml (6 new URLs)
- blog/index.html (3 new cards)
- Footer "Methodology" link on 24 pages, plus "Methodology" and "Embed This" on the calculator

## After deploying
1. Check the 3 moved URLs and 6 new URLs load.
2. Search Console: resubmit sitemap, then Request Indexing on those 9 URLs.
3. Make sure "Last updated" dates on the older guides are honest.
