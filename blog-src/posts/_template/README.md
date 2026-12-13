# New post from this template

1. `cp -R posts/_template posts/YYYY-MM-DD-short-name` (run in blog-src). The folder name is the URL, so pick it
   with the publication date in mind; renaming later needs an `aliases:` redirect.
2. Edit `index.qmd`; replace `_make_data.py`, `data.csv` and `_plot_example.py` with your own. Delete this README.
3. Preview with drafts shown: `quarto preview --profile drafts`.
4. Publish: set `draft: false` and the date, run `./publish.sh` (it renders and stages `blog-src` and `blog`),
   check `git status` for files you don't want public, then commit and push. GitHub Pages serves `blog/`.

Folders and files starting with `_` are not rendered, so this template never appears on the site.
Code results are frozen (`freeze: auto`): a cell re-runs only when the `.qmd` changes, so after editing an included
script, touch `index.qmd` or render with `--cache-refresh`.
