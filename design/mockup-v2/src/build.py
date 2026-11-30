import sys,re,pathlib
T={'§serif':"font-family: ui-serif, 'New York', 'Iowan Old Style', Georgia, serif",
'§sans':"font-family: -apple-system, BlinkMacSystemFont, 'Helvetica Neue', Arial, sans-serif",
'§mono':"font-family: ui-monospace, 'SF Mono', Menlo, monospace",
'§h2':"margin: 0; font-family: ui-serif, 'New York', 'Iowan Old Style', Georgia, serif; font-weight: 500; font-size: clamp(36px, 5vw, 64px); line-height: 1.05; letter-spacing: -0.022em",
'§eyeL':"margin: 0 0 18px; font-size: 17px; font-weight: 600; color: #806204",
'§eyeD':"margin: 0 0 18px; font-size: 17px; font-weight: 600; color: #c99a06",
'§wrap':"max-width: 1200px; margin: 0 auto; padding-left: 32px; padding-right: 32px",
'§chev':'<svg width="8" height="13" viewBox="0 0 8 13" aria-hidden="true" style="margin-left: 6px; vertical-align: -1px;"><path d="M1.5 1.5l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"></path></svg>'}
out=pathlib.Path(__file__).parent.parent/'project'
for n in sys.argv[1:]:
    s=pathlib.Path(n).read_text()
    for k,v in T.items(): s=s.replace(k,v)
    assert '§' not in s, n
    (out/(pathlib.Path(n).stem+'.dc.html')).write_text(s)
    print(n,len(s))
