c = open('gir_forest_system/dashboard.html', encoding='utf-8').read()
checks = [
    ('tab-chat panel',        'tab-chat' in c and 'class="tab-panel"' in c),
    ('GirGuard Chat nav',     'GirGuard Chat' in c),
    ('conv-list pills',       'conv-list' in c),
    ('chat-msgs wrap',        'chat-msgs-wrap' in c),
    ('chat-ta textarea',      'chat-ta' in c),
    ('chat-send button',      'chat-send' in c),
    ('New Chat button',       'chatNewConv' in c),
    ('chatSendQuick fn',      'function chatSendQuick' in c),
    ('chatRoute fn',          'function chatRoute' in c),
    ('chatRenderConvList',    'function chatRenderConvList' in c),
    ('chatDeleteConv',        'function chatDeleteConv' in c),
    ('chatSwitchConv',        'function chatSwitchConv' in c),
    ('all 6 card builders',   all(x in c for x in ['chatPipeCard','chatMovCard','chatAlertCard','chatRespCard','chatCompCard','chatDashCard'])),
    ('offline fallbacks',     'chatOfflinePipe' in c),
    ('populateAll bridge',    'populateAll(r)' in c),
    ('closing html',          '</html>' in c),
]
ok = True
for k, v in checks:
    sym = 'PASS' if v else 'FAIL'
    if not v:
        ok = False
    print('  [{}] {}'.format(sym, k))
print()
print('Lines:', c.count('\n'))
print('Result:', 'ALL PASS' if ok else 'FAIL')
