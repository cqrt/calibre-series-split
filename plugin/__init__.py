#!/usr/bin/env python3

# A calibre file type plugin that reads a series such as
# "Absolute Superman (2025)" or "Absolute Superman (2025) [5]" as it is
# imported and splits it into:
#
#   series        Absolute Superman
#   series index  5, when the brackets are there
#   #volume       2025
#
# The parentheses hold the volume. The square brackets, when present, hold
# the series number. Anything that doesn't match is left alone.

import re

from calibre.customize import FileTypePlugin


#: The lookup name of the custom column that takes the volume. Change this if
#: your column is called something else.
VOLUME_COLUMN = '#volume'

#: "Series name (volume)", with an optional " [series number]" after it.
SPLIT = re.compile(
    r'^(?P<series>.*?)\s*\(\s*(?P<volume>\d+(?:\.\d+)?)\s*\)'
    r'\s*(?:\[\s*(?P<index>\d+(?:\.\d+)?)\s*\])?\s*$'
)


class SeriesSplit(FileTypePlugin):
    name = 'Series Split'
    description = (
        'Splits a series like "Absolute Superman (2025)" on import: the '
        'volume in the parentheses goes to the Volume column, a number in '
        'square brackets becomes the series index, and the series name is '
        'left without them.'
    )
    author = 'Matt Mckenzie'
    version = (1, 0, 0)
    minimum_calibre_version = (6, 0, 0)

    # Run for every format that is added.
    file_types = {'*'}
    on_postimport = True
    supported_platforms = ['windows', 'osx', 'linux']

    def postimport(self, book_id, book_format, db):
        try:
            self.split(book_id, db)
        except Exception as err:
            # A plugin must never break an import.
            print(f'Series Split: book {book_id} was left alone: {err!r}')

    def split(self, book_id, db):
        if not self.has_volume_column(db):
            return
        mi = db.get_metadata(book_id, get_cover=False, get_user_categories=False)
        found = SPLIT.match((mi.series or '').strip())
        if found is None:
            return

        mi.series = found.group('series').strip()
        if found.group('index'):
            mi.series_index = float(found.group('index'))
        mi.set(VOLUME_COLUMN, self.volume_value(db, found.group('volume')))
        db.set_metadata(book_id, mi, ignore_errors=True)

    def volume_value(self, db, raw):
        datatype = self.volume_datatype(db)
        if datatype == 'int':
            return int(float(raw))
        if datatype == 'float':
            return float(raw)
        return raw

    def columns(self, db):
        return getattr(db, 'field_metadata', None)

    def has_volume_column(self, db):
        columns = self.columns(db)
        if columns is not None:
            return VOLUME_COLUMN in columns
        labels = getattr(db, 'custom_column_label_map', None)
        if isinstance(labels, dict):
            return VOLUME_COLUMN.lstrip('#') in labels
        return False

    def volume_datatype(self, db):
        columns = self.columns(db)
        if columns is None:
            return None
        try:
            return columns[VOLUME_COLUMN].get('datatype')
        except Exception:
            return None

