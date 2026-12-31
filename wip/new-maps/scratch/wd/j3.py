edits = [
('''          renderer.queueTag('p' + player.id, player.name, colour, sub,
''',
'''          renderer.queueTag('p' + player.id, (custom && custom.name) || player.name, colour, sub,
'''),
]
