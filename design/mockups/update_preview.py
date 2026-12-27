"""Puts new shapes from /tmp/lk/<style>.json into lock-concepts.html. The viewer and the current design in the page stay as they are."""
import json
F='design/mockups/lock-concepts.html'; t=open(F).read(); a=t.index('window.COMMON='); m=t.index(';window.DATA=',a); z=t.index('</script>',m)
D=json.loads(t[m+13:z]); A={k:json.load(open(f'/tmp/lk/{k}.json')) for k in ('soft','aqueduct','bridge','brutalist')}
X={n:A['soft'][n] for n in ('shell','boards','sleds','cards','cables','plugs')}; D={'current':D['current'],**{k:{n:v[n] for n in ('base','gate','mid','tower','ties')} for k,v in A.items()}}
j=lambda o: json.dumps(o,separators=(',',':')); open(F,'w').write(t[:a]+'window.COMMON='+j(X)+';window.DATA='+j(D)+t[z:]); print('page updated')
