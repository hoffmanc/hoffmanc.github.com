#!/bin/bash

export PS4='+[$EPOCHREALTIME] '
set -e

git co publish
git reset --hard dev

find . -name '*html' | while read f;
do
  echo `dirname $f`
  [[ `dirname $f` == "./templates" ]] && continue
  cat templates/header.html $f templates/footer.html > $f.tmp
  mv $f.tmp $f
done

echo "commit? [y/N]"
if [[ `read` == "y" ]]
then
  find . -name '*html' | xargs git add
  git commit "publish"
else
  exit
fi

echo "push? [y/N]"
[[ `read` == "y" ]] && git push origina publish
