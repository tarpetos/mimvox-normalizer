# Mimvox normalizer

Makes and trains **Normox**, the small model that turns numbers, units, dates, Roman numerals and abbreviations into
words: "У 2014 році він проїхав 5 км" becomes "У дві тисячі чотирнадцятому році він проїхав п'ять кілометрів".
[Mimvox](https://github.com/tarpetos/mimvox) needs this before speech.

## How it works

1. **Code** finds the places in the text and reads the number. Normox never makes a number up.
2. **Tables** of [Unicode CLDR](https://cldr.unicode.org) give every way to say it: all cases, genders and unit forms.
3. **Normox** reads the sentence and picks one of them. It is a file of 2.5 MB for each language.

The training text is ordinary text from the internet. Where a writer used words ("п'ять кілометрів"), the program puts
digits ("5 км"), and the writer's words are the right answer. Nobody labels anything by hand.

Languages: Czech, French, German, Italian, Polish, Portuguese, Russian, Spanish and Ukrainian.
[docs/design.md](docs/design.md) tells more, with the results so far.

## Set up

Python 3.14 and [uv](https://docs.astral.sh/uv/) on Linux, or on Windows with an NVIDIA card. Pick the line for the graphics
card:

| Card | Command |
| --- | --- |
| NVIDIA | `uv sync --extra cuda` |
| AMD, Linux only | `uv sync --extra rocm` |
| none | `uv sync --extra cpu` |

The AMD version of PyTorch is a 6 GB download. It brings its own ROCm, so the system needs only the kernel driver.

Then use `uv run --no-sync normalizer …`. `normalizer card` shows the card that will be used.

## Train

```bash
uv run --no-sync normalizer prepare uk --text data/texts/uk-train.parquet --held data/texts/uk-held.parquet
uv run --no-sync normalizer train uk
```

`prepare` needs two parquet files with a column `text`. We use [FineWeb-2](https://huggingface.co/datasets/HuggingFaceFW/fineweb-2)
(ODC-By 1.0). `train` prints the address of the training page, <http://localhost:8765>. The result is
`runs/<name>/normox.safetensors`. After a change of the training pairs, `--start runs/<name>/normox.safetensors` trains on
from that model instead of from the beginning.

### On several PCs

On the main PC:

```bash
uv run --no-sync normalizer train uk --share
```

It prints the address of the page, such as `http://192.168.0.10:8765/`, which opens on any device in the local network,
and a command for the other PCs. They need this repository and `uv sync`, nothing else: the training data comes
from the main PC once. NVIDIA and AMD cards can work together, a slow card does not hold up a fast one, and a PC can join
or leave at any time. The main PC must be reachable on port 8765 from the local network.

## Use

| Command | What it does |
| --- | --- |
| `normalizer say runs/<name>/normox.safetensors uk "Було 5 людей"` | reads one text |
| `normalizer check runs/<name>/normox.safetensors uk` | tests a model and shows its mistakes |
| `normalizer speed runs/<name>/normox.safetensors uk` | measures speed on the processor |
| `normalizer shrink runs/<name>/normox.safetensors normox-uk.safetensors --bits 8` | writes the model in 8 bits for each weight, 2.5 MB instead of 10 |

## Add a language

1. `normalizer fetch cs` writes `languages/cs/cldr.json` from Unicode's tables.
2. `languages/cs/additions.json` holds what CLDR lacks or has wrong: money, short forms, abbreviations. May stay `{}`.
3. `languages/cs/test.txt` holds sentences checked by a person who speaks the language.
4. `prepare` and `train`, as above.

## Questions and problems

[Open an issue](https://github.com/tarpetos/mimvox-normalizer/issues). Wrong forms in a language you speak are the most
useful reports. Pull requests are open to collaborators only, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

[MIT](LICENSE). The language tables come from Unicode CLDR and keep their own licence, see
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
