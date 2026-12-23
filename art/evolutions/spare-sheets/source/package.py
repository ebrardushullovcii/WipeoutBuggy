"""Like ../../day-out/source/package.py, for the sheets: python drape.py, then python package.py, then python surfers.py"""
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__)) + '/start.py', encoding='utf8').read())
MODEL = 'spare_sheets.py'
exec(open(os.path.join(HOME, '..', 'day-out', 'source', 'package.py'), encoding='utf8').read())
