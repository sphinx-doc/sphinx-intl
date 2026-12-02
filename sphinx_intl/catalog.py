import os
import re

from babel.messages import mofile, pofile

_STRING_RE = r'"(?:[^"\\]|\\.)*"'
_STRING_LINE = re.compile(rf"^{_STRING_RE}$")
_KEYWORD_LINE = re.compile(
    rf"^(msgctxt|msgid_plural|msgid|msgstr\[\d+\]|msgstr)\s*({_STRING_RE})?$"
)


def load_po(filename, **kwargs):
    """read po/pot file and return catalog object

    :param unicode filename: path to po/pot file
    :param kwargs: keyword arguments to forward to babel's read_po call
    :return: catalog object
    """
    # pre-read to get charset
    with open(filename, "rb") as f:
        cat = pofile.read_po(f)
    charset = cat.charset or "utf-8"

    # To decode lines by babel, read po file as binary mode and specify charset for
    # read_po function.
    with open(filename, "rb") as f:  # FIXME: encoding VS charset
        return pofile.read_po(f, charset=charset, **kwargs)


def check_po_syntax(filename):
    """check the syntax of a po/pot file without loading it

    babel's parser silently accepts some invalid files (for example a repeated
    ``msgstr``), so the entry structure is checked here.

    :param unicode filename: path to po/pot file
    :return: list of ``(line number, message)`` tuples, empty if no error found
    :rtype: list
    """
    with open(filename, "rb") as f:
        text = f.read().decode("utf-8", errors="replace")
    text = text.removeprefix("\ufeff")

    errors = []
    # state is the last keyword of the entry being read: None means that no entry is
    # being read (at the start of the file, or an entry was just completed).
    state = None
    for lineno, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            if state in ("msgstr", "msgstr[]"):
                state = None
            continue

        if _STRING_LINE.match(line):
            if state is None:
                errors.append((lineno, "unexpected string, no keyword before it"))
            continue

        m = _KEYWORD_LINE.match(line)
        if not m or m.group(2) is None:
            head = re.match(r"^(msgctxt|msgid_plural|msgid|msgstr(?:\[\d+\])?)\b", line)
            if head:
                what = "missing string" if m else "unterminated or invalid string"
                errors.append((lineno, f"{what} after {head.group(1)}"))
                # go on as if the line was valid to avoid follow-up errors
                state = (
                    "msgstr[]" if head.group(1).startswith("msgstr[") else head.group(1)
                )
            else:
                errors.append((lineno, "syntax error, unknown keyword"))
            continue

        keyword = m.group(1)
        if keyword.startswith("msgstr["):
            keyword = "msgstr[]"

        if keyword == "msgctxt":
            expected = state in (None, "msgstr", "msgstr[]")
        elif keyword == "msgid":
            expected = state in (None, "msgctxt", "msgstr", "msgstr[]")
        elif keyword in ("msgid_plural", "msgstr"):
            expected = state == "msgid"
        else:  # msgstr[N]
            expected = state in ("msgid_plural", "msgstr[]")

        if not expected:
            if state is None:
                errors.append((lineno, f"{m.group(1)} without a preceding msgid"))
            elif keyword == "msgstr" and state in ("msgstr", "msgstr[]"):
                errors.append((lineno, "duplicate msgstr"))
            else:
                errors.append((lineno, f"unexpected {m.group(1)} after {state}"))
        state = keyword

    if state in ("msgctxt", "msgid", "msgid_plural"):
        errors.append((len(text.splitlines()), f"missing msgstr after {state}"))
    return errors


def dump_po(filename, catalog, **kwargs):
    """write po/pot file from catalog object

    :param unicode filename: path to po file
    :param catalog: catalog object
    :param kwargs: keyword arguments to forward to babel's write_po call; also
                    accepts a deprecated `line_width` option to forward to
                    write_po's `width` option
    :return: None
    """
    dirname = os.path.dirname(filename)
    os.makedirs(dirname, exist_ok=True)

    # (compatibility) line_width was the original argument used to forward
    # line width hints into write_po's `width` argument; if provided,
    # set/override the width value
    if "line_width" in kwargs:
        kwargs["width"] = kwargs["line_width"]
        del kwargs["line_width"]

    # Because babel automatically encode strings, file should be open as binary mode.
    with open(filename, "wb") as f:
        pofile.write_po(f, catalog, **kwargs)


def write_mo(filename, catalog, **kwargs):
    """write mo file from catalog object

    :param unicode filename: path to mo file
    :param catalog: catalog object
    :return: None
    """
    dirname = os.path.dirname(filename)
    os.makedirs(dirname, exist_ok=True)

    with open(filename, "wb") as f:
        mofile.write_mo(f, catalog, **kwargs)


def translated_entries(catalog):
    return [m for m in catalog if m.id and m.string]


def fuzzy_entries(catalog):
    return [m for m in catalog if m.id and m.fuzzy]


def untranslated_entries(catalog):
    return [m for m in catalog if m.id and not m.string]


def update_with_fuzzy(catalog, catalog_source):
    """update catalog by template catalog with fuzzy flag.

    :param catalog: catalog object to be updated
    :param catalog_source: catalog object as a template to update 'catalog'
    :return: None
    """
    catalog.update(catalog_source)
