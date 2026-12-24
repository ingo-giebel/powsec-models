import sys,zipfile,re,xml.etree.ElementTree as E
z=zipfile.ZipFile(sys.argv[1]);n=[x for x in z.namelist() if 'data' in x.lower() and x.endswith('.xml')][0]
s=None
for ev,e in E.iterparse(z.open(n),events=('end',)):
    t=e.tag.split('}')[-1]
    if t=='Series':
        d=' | '.join((x.text or '') for x in e.iter() if x.tag.endswith('AnnotationText'))
        if re.search(r'total assets',d,re.I):
            o=[x.get('TIME_PERIOD') for x in e.iter() if x.tag.endswith('Obs')]
            print({k.split('}')[-1]:v for k,v in e.attrib.items()},d[:300],len(o),o[0],o[-1])
        e.clear()
