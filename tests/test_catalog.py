"""
    test_catalog
    ~~~~~~~~~~~~

    Test functions that implements catalog related features.

    :copyright: Copyright 2019 by Takayuki SHIMIZUKAWA.
    :license: BSD, see LICENSE for details.
"""
from babel.messages import Catalog, Message

from sphinx_intl import catalog


def test_write_and_read_po_file_with_non_ascii_string(temp):
    from sphinx_intl import catalog

    cat = Catalog(locale='ja', domain='domain', fuzzy=False)
    msg = Message('Hello World', 'こんにちは世界')
    cat[msg.id] = msg

    po_file = (temp / 'domain.po')
    catalog.dump_po(po_file, cat)
    cat2 = catalog.load_po(po_file)

    assert cat2[msg.id].string == msg.string


def test_fuzzy_flag_on_catalog_update():
    from sphinx_intl import catalog

    cat = Catalog(locale='ja', domain='domain', fuzzy=False)
    msg = Message('Hello Internationalized Sphinx World !',
                  'こんにちは国際化されたSphinxの世界!')
    cat[msg.id] = msg
    assert not msg.fuzzy

    cat_src = Catalog(locale='en', domain='domain', fuzzy=False)
    msg_src = Message('Hello Internationalized Sphinx World ?')
    cat_src[msg_src.id] = msg_src

    catalog.update_with_fuzzy(cat, cat_src)
    assert msg.id not in cat
    assert cat[msg_src.id].fuzzy


def _check(tmp_path, text):
    po = tmp_path / 'test.po'
    po.write_text(text, encoding='utf-8')
    return catalog.check_po_syntax(str(po))


def test_check_po_syntax_valid(tmp_path):
    text = (
        'msgid ""\nmsgstr ""\n"Content-Type: text/plain; charset=UTF-8\\n"\n\n'
        '#: a.rst:3\n#, fuzzy\nmsgid "a"\nmsgstr "b"\n\n'
        'msgctxt "ctx"\nmsgid "one"\nmsgid_plural "many"\n'
        'msgstr[0] "un"\nmsgstr[1] "des"\n\n'
        'msgid ""\n"multi"\n"line"\nmsgstr ""\n"multi"\n'
        '#~ msgid "old"\n#~ msgstr "vieux"\n'
    )
    assert _check(tmp_path, text) == []


def test_check_po_syntax_duplicate_msgstr(tmp_path):
    text = 'msgid "a"\nmsgstr "b"\nmsgstr "c"\n'
    assert _check(tmp_path, text) == [(3, 'duplicate msgstr')]


def test_check_po_syntax_errors(tmp_path):
    assert _check(tmp_path, 'msgid "a"\n') == [(1, 'missing msgstr after msgid')]
    assert _check(tmp_path, 'msgstr "b"\n') == [(1, 'msgstr without a preceding msgid')]
    assert _check(tmp_path, 'msgid "a"\nmsgid "b"\nmsgstr ""\n') == [
        (2, 'unexpected msgid after msgid')
    ]
    assert _check(tmp_path, 'msgid "a"\nmsgstr "b\n') == [
        (2, 'unterminated or invalid string after msgstr')
    ]
    assert _check(tmp_path, 'what\nmsgid "a"\nmsgstr "b"\n') == [
        (1, 'syntax error, unknown keyword')
    ]
    assert _check(tmp_path, 'msgid "a"\nmsgid_plural "b"\nmsgstr "c"\n') == [
        (3, 'unexpected msgstr after msgid_plural')
    ]
    assert _check(tmp_path, '"orphan"\n') == [
        (1, 'unexpected string, no keyword before it')
    ]
