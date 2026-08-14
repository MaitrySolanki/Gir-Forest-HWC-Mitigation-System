content = open('gir_forest_system/chat.html', encoding='utf-8').read()
lines = content.count('\n')
checks = [
    ('DOCTYPE present',        '<!DOCTYPE html>' in content),
    ('body tag',               '<body>' in content),
    ('layout div',             'class="layout"' in content),
    ('sidebar',                'class="sidebar"' in content),
    ('messages div id=msgs',   'id="msgs"' in content),
    ('textarea id=ci',         'id="ci"' in content),
    ('send button id=sbtn',    'id="sbtn"' in content),
    ('welcome screen',         'id="welcome"' in content),
    ('typing animation',       'tdots' in content),
    ('IBM Granite badge',      'IBM Granite' in content),
    ('all 6 card builders',    all(x in content for x in ['pipeCard','movCard','alertCard','respCard','compCard','dashCard'])),
    ('offline fallbacks',      'offlinePipe' in content),
    ('body not overflow-hidden', 'overflow: hidden' not in content.split('<script>')[0]),
    ('closing script tag',     '</script>' in content),
    ('closing body tag',       '</body>' in content),
    ('closing html tag',       '</html>' in content),
]
print('File: {:,} bytes | {} lines'.format(len(content), lines))
all_ok = True
for label, result in checks:
    status = 'PASS' if result else 'FAIL'
    if not result:
        all_ok = False
    print('  [{}] {}'.format(status, label))
print()
print('Result:', 'ALL CHECKS PASSED' if all_ok else 'SOME CHECKS FAILED')
