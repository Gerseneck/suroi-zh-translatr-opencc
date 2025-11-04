# Convers missing strings of tw.hjson from zh.hjson using opencc for suroi
# Copyright (C) 2025  Gerseneck
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

from __future__ import annotations

import argparse
import collections
import os
import pathlib as pl

import opencc
import hjson



parser: argparse.ArgumentParser = argparse.ArgumentParser(description='Converts missing strings of tw.hjson from zh.hjson using opencc')
parser.add_argument('dir', help='Directory of suroi.')
lang: argparse._ArgumentGroup = parser.add_mutually_exclusive_group(required=True)
lang.add_argument('-e', help='Compare missing strings from en.hjson', action='store_true')
lang.add_argument('-zh', help='Compare missing strings from zh.hjson', action='store_true')
args: argparse.Namespace = parser.parse_args()
converter: opencc.OpenCC = opencc.OpenCC('s2twp.json')

SRC_DIR: pl.Path = pl.Path(args.dir)
TRANSLATIONS_DIR: pl.Path = SRC_DIR / 'client' / 'src' / 'translations'
en: collections.OrderedDict
zh: collections.OrderedDict
tw: collections.OrderedDict


def get_differences(a: dict | set, b: dict | set) -> set:
    a = set(a)
    b = set(b)
    return a - b if len(a) > len(b) else b - a


def translate_missing(zh: dict, missing: set) -> collections.OrderedDict:
    keys = collections.OrderedDict()
    for i in missing:
        try:
            keys[i] = zh[i]
        except KeyError:
            pass

    for key in keys:
        keys[key] = converter.convert(zh[key])

    return keys


def sort_result(original: dict, template: list) -> collections.OrderedDict:
    return collections.OrderedDict({k: original.get(k) for k in template if original.get(k)})


def main() -> None:
    if not SRC_DIR.exists() or SRC_DIR.is_file():
        print('The directory specified does not exist.')
        return

    if not TRANSLATIONS_DIR.exists() or TRANSLATIONS_DIR.is_file():
        print('Suroi is not found in the directory specified!')
        return

    with (TRANSLATIONS_DIR / 'en.hjson').open('r') as f:
        en = hjson.loads(f.read())

    with (TRANSLATIONS_DIR / 'zh.hjson').open('r') as f:
        zh = hjson.loads(f.read())

    with (TRANSLATIONS_DIR / 'tw.hjson').open('r') as f:
        tw = hjson.loads(f.read())

    missing_keys: set

    en_missing: set = get_differences(tw, en)
    zh_missing: set = get_differences(tw, zh)
    zh_extras: set = get_differences(en_missing, zh_missing)

    if args.e:
        missing_keys = en_missing
    if args.zh:
        missing_keys = zh_missing
        
    new_keys = sort_result(translate_missing(zh, missing_keys), list(zh.keys()))

    tw.update(new_keys)
    tw = sort_result(tw, list(zh.keys()))

    updated_hjson = hjson.dumps(tw)

    new_file_path = pl.Path(os.getcwd()).expanduser() / 'tw.hjson'

    print(f'New additions: {hjson.dumps(new_keys)}')
    print(f'New file saved to {new_file_path}')

    with (new_file_path).open('w+') as f:
        f.write(updated_hjson)


if __name__ == '__main__':
    main()
