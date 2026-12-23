exec(open('source/portraits.py').read())
for view in ['lineup','faces']:
 os.environ['VIEW']=view
 exec(open('source/views.py').read())
exec(open('source/crowd.py').read())
