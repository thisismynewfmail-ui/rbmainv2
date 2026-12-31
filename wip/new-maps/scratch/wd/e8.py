edits = [
('''            elif here is not None and here[3]:
                out["here"] = here[3]
''',
'''            elif here is not None and here[3]:
                out["here"] = [here[3], 1 if here[2] > 0.15 else 0]
'''),
]
