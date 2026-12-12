from isolated import D,TEST,FIXTURE,query,start,finish,snapshot
base=start(21)
query(TEST,'legacy22',(D/'legacy22.sql').read_text())
snapshot(TEST,'legacy','stage44_legacy')
query(TEST,'ranks',(D/'test_ranks.sql').read_text(),save='ranks.csv')
query(TEST,'actual',(D/'test_actual.sql').read_text(),{'fixture':FIXTURE},save='actual.jsonl')
finish(base,['stage44_legacy'])
