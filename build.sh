#!/bin/bash

export PS4='+[$EPOCHREALTIME] '
set -ex

git rebase main
git checkout main
git reset --hard dev
