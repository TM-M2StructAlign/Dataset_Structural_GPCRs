from pathlib import Path
p=Path('low/src/TMM.cpp')
s=p.read_bytes()
for a,b in [(b'output_pair(Iname[i], Iname[j], i, j, tt, uu);',b'Pdis[k].clear();'),(b'Pscore.push_back(tmp);',b'Pscore.emplace_back(); Pscore.back().swap(tmp);'),(b'save_seq();',b'save_seq(); exit(0);')]:
 assert a in s
 s=s.replace(a,b)
p.write_bytes(s)
