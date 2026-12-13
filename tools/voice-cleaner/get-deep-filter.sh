#!/bin/sh
# Downloads DeepFilterNet's ready-made speech noise remover (MIT/Apache, runs on CPU, no Python needed).
D="$HOME/.cache/deep-filter"; B="$D/deep-filter"
[ -x "$B" ] || { mkdir -p "$D" && curl -sSL -o "$B" https://github.com/Rikorose/DeepFilterNet/releases/download/v0.5.6/deep-filter-0.5.6-x86_64-unknown-linux-musl && chmod +x "$B"; }
echo "$B"
