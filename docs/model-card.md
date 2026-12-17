---
license: mit
language:
  - uk
tags:
  - text-normalization
  - text-to-speech
datasets:
  - HuggingFaceFW/fineweb-2
---

# Normox

A small model (2.5 million parameters, 2.5 MB) that helps to turn numbers, units, dates, Roman numerals and abbreviations
into words before speech synthesis: "У 2014 році він проїхав 5 км" becomes "У дві тисячі чотирнадцятому році він
проїхав п'ять кілометрів".

Normox does not write text. A program finds the places and reads the numbers, tables give every way to say them, and
Normox picks the one that fits the sentence. So it can choose a wrong form, but it never makes a number up.

## Use

The model needs the program and the tables from
[tarpetos/mimvox-normalizer](https://github.com/tarpetos/mimvox-normalizer):

```bash
git clone https://github.com/tarpetos/mimvox-normalizer
cd mimvox-normalizer
uv sync --extra cpu
uvx --from huggingface_hub hf download tarpetos/normox uk/normox.safetensors --local-dir .
uv run --no-sync normalizer say uk/normox.safetensors uk "У 2014 році він проїхав 5 км"
```

Take the model and the program of the same version: the versions here have the same names as the
[releases](https://github.com/tarpetos/mimvox-normalizer/releases) there.

## Languages

Ukrainian.

## Training

Trained from zero on Ukrainian text of [FineWeb-2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2) (ODC-By 1.0).
Where a writer used words, the training text has digits, and the writer's words are the right answer. The
[design notes](https://github.com/tarpetos/mimvox-normalizer/blob/master/docs/design.md) have the details and results.

## Limits

It makes mistakes, mostly in the case or gender of a number where the sentence leaves more than one reading open. Please
[report wrong forms](https://github.com/tarpetos/mimvox-normalizer/issues).

## Licence

MIT. The language tables come from Unicode CLDR and keep the Unicode License V3, see `THIRD_PARTY_NOTICES.md`.
