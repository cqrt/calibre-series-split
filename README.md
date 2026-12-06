# Series Split

A calibre plugin that copies the volume out of a series as a book is added, without changing the series.

It reads a series like:

    Absolute Superman (2025) [5]

and stores:

| Field | Value |
| --- | --- |
| Series | Absolute Superman (2025) (left as it arrived) |
| Volume (`#volume`) | 2025 |

A trailing `[5]` is left to calibre, which already stores it as the series index.



The parentheses hold the volume. Books whose series doesn't have that shape are not touched.

## Install

1. Download `series-split.zip` from the latest release.
2. In calibre: Preferences → Plugins → Load plugin from file.
3. Choose the zip and restart calibre.

From then on it runs for every added book, after the metadata has been read.

## The column

The plugin writes to a custom column with the lookup name `#volume`. If yours is called something else, edit `VOLUME_COLUMN` at the top of `__init__.py`, rebuild the zip, and install it again.

## Build the zip

    ./make.ps1

The zip is written to `dist/series-split.zip` with `__init__.py` at its root, which is what calibre expects.

## When a book is missed

Every book the plugin looks at gets a line in `series-split.log`, in the calibre configuration folder. On Windows that is `%APPDATA%\calibre\series-split.log`. The line says what the series looked like and what happened, or why nothing did, which is what to check if a volume doesn't arrive.

## Limits

- Only one shape: `name (volume)`, with ` [series number]` optional. A series with text inside the parentheses is left alone.
- It runs on add only, from the calibre program. `calibredb add` does not run file type plugins.
- For books already in the library, use the bulk Search & replace rule.




