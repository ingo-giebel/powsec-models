import sys,re,html
t=open(sys.argv[1],encoding='utf-8',errors='replace').read()
t=re.sub(r'(?is)<(script|style|svg|noscript)\b.*?</\1>',' ',t)
t=re.sub(r'(?i)<(br|/p|/li|/h\d|/tr|/div)[^>]*>','\n',t); t=html.unescape(re.sub(r'<[^>]+>',' ',t))
t=re.sub(r'[ \t\r\xa0]+',' ',t); print(re.sub(r'\n\s*\n+','\n',t))
