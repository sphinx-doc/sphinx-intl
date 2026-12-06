=====
Basic
=====

.. contents::
   :local:

Basic Features
===============

* create or update po files from pot files.
* build mo files from po files.

Optional features
==================
These features depends on the `Transifex Client`_ tool.
Please refer Installation_ section to install it.

* create ``.transifexrc`` file from environment variable, without interactive
  input.
* create ``.tx/config`` file without interactive input.
* update ``.tx/config`` file from locale/pot files automatically.
* build mo files from po files in the locale directory.

You need to use `tx` command for below features:

* ``tx push -s`` : push pot (translation catalogs) to transifex.
* ``tx pull -l ja`` : pull po (translated catalogs) from transifex.

.. _Transifex Client: https://github.com/transifex/cli


pre-commit
==========

sphinx-intl provides a `pre-commit <https://pre-commit.com/>`_ hook that runs
``sphinx-intl update`` when ``.pot`` files change. Add it to your
``.pre-commit-config.yaml``::

   repos:
     - repo: https://github.com/sphinx-doc/sphinx-intl
       rev: v2.5.0  # use the latest release tag
       hooks:
         - id: sphinx-intl-update
           args: [-d, locales, -p, _build/gettext, -l, ja]

Run ``sphinx-build -b gettext`` to refresh the ``.pot`` files before committing.


Installation
=============

It is strongly recommended to use virtualenv/venv for this procedure::

   $ pip install sphinx-intl

If you want to use `Optional Features`_, you need install Transifex CLI tool.
Please refer to `Installation instructions <https://github.com/transifex/cli>`_.

