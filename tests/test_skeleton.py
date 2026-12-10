from importlib import import_module


def test_packages_import():
    for name in ("src.extract", "src.formula", "src.reason", "src.lean"):
        import_module(name)
