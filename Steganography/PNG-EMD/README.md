# EMD Extract

Extracts data hidden with Exploiting Modification Direction (EMD) steganography
(Zhang & Wang, 2006), as described in `Data_hiding_by_EMD_optimal_pixel_grouping.pdf`.

Pixels are grouped by `n` along the x-axis; each group yields a base-(2n+1)
digit via `f(g1,...,gn) = sum(gi * i) mod (2n+1)`. Digits are then packed
big-endian into bytes.

## Usage

```
python3 emd_extract.py file.png -n 2 -l 543 -d 9 -o message.txt
```

- `-n`: pixels per group · `-l`: message length in bytes · `-d`: base-(2n+1)
  digits per byte (embedder-specific, override if output looks garbled)
