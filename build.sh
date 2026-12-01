#!/bin/bash

export PS4='+[$EPOCHREALTIME] '
set -e

git co publish
git reset --hard dev

find . -name '*html' | while read f;
do
  [[ `dirname $f` == "./templates" ]] && continue
  cat templates/header.html $f templates/footer.html > $f.tmp
  mv $f.tmp $f
done

echo "commit? [y/N]"
read a
if [[ "$a" == "y" ]]
then
  find . -name '*html' | xargs git add
  git commit -m "publish"
else
  exit
fi

echo "force push? [y/N]"
read a
[[ "$a" == "y" ]] \
  && git push --force origina publish
