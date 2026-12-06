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

import os
import re
import time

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
    version = (1, 0, 1)
    minimum_calibre_version = (6, 0, 0)

    # Run for every format that is added.
    file_types = {'*'}
    on_postimport = True
    supported_platforms = ['windows', 'osx', 'linux']

    def postimport(self, book_id, book_format, db):
        try:
            self.split(self.database(db), book_id)
        except Exception as err:
            # A plugin must never break an import.
            self.log(f'book {book_id}: stopped with {err!r}')

    def database(self, db):
        """The modern API when one is behind the object calibre hands over.

        The add job passes its library wrapper, whose metadata cache is not
        safe to write through from a plugin. The new api beneath it is.
        """
        return getattr(db, 'new_api', None) or db

    def split(self, db, book_id):
        mi = db.get_metadata(book_id, get_cover=False, get_user_categories=False)
        series = (mi.series or '').strip()
        found = SPLIT.match(series)
        if found is None:
            self.log(f'book {book_id}: series {series!r} did not match')
            return
        datatype = self.volume_datatype(db)
        if datatype is None:
            self.log(f'book {book_id}: there is no {VOLUME_COLUMN} column')
            return

        value = found.group('volume')
        if datatype == 'int':
            value = int(float(value))
        elif datatype == 'float':
            value = float(value)

        mi.series = found.group('series').strip()
        if found.group('index'):
            mi.series_index = float(found.group('index'))
        mi.set(VOLUME_COLUMN, value)
        db.set_metadata(book_id, mi, ignore_errors=True)
        self.log(
            f'book {book_id}: {series!r} -> series {mi.series!r}, '
            f'index {mi.series_index}, volume {value!r}',
        )

    def volume_datatype(self, db):
        try:
            return db.field_metadata[VOLUME_COLUMN].get('datatype')
        except Exception:
            return None

    def log(self, message):
        """A line in the calibre configuration folder, for when a book is missed."""
        try:
            from calibre.constants import config_dir

            path = os.path.join(config_dir, 'series-split.log')
            with open(path, 'a', encoding='utf-8') as log:
                log.write(f'{time.strftime("%Y-%m-%d %H:%M:%S")} {message}\n')
        except Exception:
            pass


