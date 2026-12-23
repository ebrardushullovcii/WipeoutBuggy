"""Every script of this folder starts with this one."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.dirname(HERE)
NAME = 'DayOut'
exec(open(HERE + '/base.py', encoding='utf8').read())
