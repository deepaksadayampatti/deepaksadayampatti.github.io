import re,sys,pathlib
P=pathlib.Path(__file__).parent.parent
(P/'preview').mkdir(exist_ok=True)
for n in ['Main','CaseStudy','Phone']:
    s=(P/'project'/(n+'.dc.html')).read_text()
    s=s.replace('<script src="./support.js"></script>','').replace('<x-dc>','').replace('</x-dc>','').replace('<helmet>','').replace('</helmet>','')
    s=re.sub(r'<script type="text/x-dc".*?</script>','',s,flags=re.S)
    def iff(m):
        return m.group(2) if m.group(1)=='true' else ''
    s=re.sub(r'<sc-if value="[^"]*" hint-placeholder-val="\{\{ (true|false) \}\}">(.*?)</sc-if>',iff,s,flags=re.S)
    def forr(m): return m.group(2)*int(m.group(1))
    s=re.sub(r'<sc-for list="[^"]*" as="\w+" hint-placeholder-count="(\d+)">(.*?)</sc-for>',forr,s,flags=re.S)
    s=re.sub(r'min-height: \d+px; background: #ffffff; color','background: #ffffff; color',s,1)
    s=re.sub(r'height: 5200px; overflow: hidden;','',s,1)
    (P/'preview'/(n+'.html')).write_text(s)
