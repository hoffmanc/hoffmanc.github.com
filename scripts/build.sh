#!/usr/bin/env bash
set -euo pipefail

# Run from the repository root.
rm -rf publish
mkdir -p publish

# Copy the checked-out site, including downloaded LFS files.
# Exclude Git metadata and the output directory itself.
rsync -a \
  --exclude='/.git/' \
  --exclude='/publish/' \
  --exclude='/books/' \
  --exclude='/feelies/' \
  ./ publish/

# Wrap each HTML file with the shared header and footer.
while IFS= read -r -d '' file; do
  if [[ "$(dirname "$file")" == *"templates"* ]]; then
    continue
  fi

  tmp="${file}.tmp"
  cat publish/templates/header.html "$file" publish/templates/footer.html > "$tmp"
  mv "$tmp" "$file"
done < <(find publish -type f -name '*.html' -print0)

# Books section
cat templates/header.html templates/books/header.html > publish/books.html

while IFS=$',' read -r alast afirst title isbn url; do
  echo "<li>" > /tmp/book

  [[ "$url" != "" ]] && echo "<a href=\"$url\">" >> /tmp/book

  if ! [[ -f images/$isbn-S.jpg ]]
  then
    curl -o images/$isbn-S.jpg https://covers.openlibrary.org/b/isbn/${isbn}-S.jpg
  fi

  sed "s@ISBN@$isbn@g" templates/books/book.html \
    | sed "s@AUTHOR@$afirst $alast@g" \
    | sed "s@TITLE@$title@g" \
    >> /tmp/book

  [[ "$url" != "" ]] && echo "</a>" >> /tmp/book
  echo "</li>" >> /tmp/book
  cat /tmp/book >> publish/books.html
done < books/list

cat templates/books/footer.html templates/footer.html >> publish/books.html

# Gallery
cat templates/header.html templates/gallery/header.html > /tmp/gallery

ls gallery/*.jpg | while read img;
do
  echo "<li><img src=\"$img\" /></li>" >> /tmp/gallery
done

cat /tmp/gallery templates/gallery/footer.html templates/footer.html > publish/gallery.html

# Avoid GitHub Pages' default Jekyll processing.
touch publish/.nojekyll
