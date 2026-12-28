"""Puts the pictures together into README.md. Every picture's description is read from the picture itself."""
import os, re
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); SITE = 'https://sasi-visvan.vercel.app'
def pic(k, width='100%', href=''):
    alt = re.search(r'<title>(.*?)</title>', open(f'{ROOT}/assets/{k}-light.svg').read())[1]
    p = f'<picture><source media="(prefers-color-scheme: dark)" srcset="assets/{k}-dark.svg"><img src="assets/{k}-light.svg" width="{width}" alt="{alt}"></picture>'
    return f'<a href="{href}">{p}</a>' if href else p
row = lambda items, width: '<p align="center">\n' + '\n'.join(pic(k, width, u) for k, u in items) + '\n</p>'
work = lambda s: f'{SITE}/#/work/{s}'; gh = 'https://github.com/Sasivisvan/'
open(f'{ROOT}/README.md', 'w').write('\n\n'.join([
    pic('hero', href=SITE), pic('about'),
    row([('go-portfolio', SITE), ('go-linkedin', 'https://www.linkedin.com/in/sasi-visvan'), ('go-leetcode', 'https://leetcode.com/u/sasivisvan'), ('go-codeforces', 'https://codeforces.com/profile/sasivisvan'),
         ('go-npm', 'https://www.npmjs.com/~sasivisvan'), ('go-huggingface', 'https://huggingface.co/sasivisvan24084'), ('go-email', 'mailto:sasivisvan@gmail.com'), ('go-projects', f'{SITE}/#/work')], '24%'),
    pic('ink'), pic('skills'),
    pic('bar-work'), pic('nexrova', href=work('nexrova')), pic('tantrotsav', href=work('tantrotsav-web')),
    pic('bar-built'), row([('codegraph', work('codegraph-context')), ('sentinel', work('mcp-sentinel')), ('stepledger', work('stepledger')), ('voidchat', gh + 'cpp_backend_chat_application'), ('frost', work('frost-alert')), ('glass', gh + 'Glass-Morphism')], '49%'),
    pic('all', href=f'{SITE}/#/work'),
    pic('bar-me'), row([('studying', ''), ('certified', ''), ('on-npm', 'https://www.npmjs.com/package/@sasivisvan/glass-morphism'), ('on-hf', 'https://huggingface.co/spaces/sasivisvan24084/coral-reef-health-monitor')], '49%'),
    pic('bar-ways'), row([('go-specimen', SITE), ('go-octo', 'https://sasi-visvan-octo.vercel.app'), ('go-sumi', 'https://sasi-visvan-sumi.vercel.app'), ('go-lamp', 'https://sasi-visvan-vilakku.vercel.app')], '24%'),
]) + '\n')
