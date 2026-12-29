import os
d=os.path.dirname(os.path.abspath(__file__))
s=open(d+'/index.html',encoding='utf-8').read()
hook="window.__ev=function(c){ return eval(c); };\n"
a="document.addEventListener('click', function(e){\n  var picker"
assert a in s
open(d+'/test.html','w',encoding='utf-8').write(s.replace(a,hook+a,1))
