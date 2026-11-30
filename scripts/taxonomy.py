import json,glob,os,re,collections
def cat(t):
    m=re.match(r'request failed with HTTP (\d+)',t)
    if m:
        c=int(m.group(1))
        if c==501 or (400<=c<500 and 'attribute' not in t): return 'R'
        return 'C'
    if re.search(r'markup|plain text|did not parse|lost the tool call|came back as type',t): return 'B'
    return 'S'
SERVER={'llamacpp':'llama.cpp','lmstudio':'LM Studio','mlx-0.32.2':'mlx-lm','ollama':'Ollama','sglang-0.5.23':'SGLang','vllm-0.34.0':'vLLM'}
AGE={'choice-required':'2024-04','choice-named':'2023-11','choice-none':'2023-11','no-parameters':'2023-11','parallel-off':'2024-06','structured-output':'2024-08','allowed-tools':'2025','allowed-required':'2025','custom-tool':'2025-08','legacy-functions':'deprecated 2023-11','single':'2023-11','streaming':'2023-11','parallel':'2023-11','parallel-streaming':'2023-11','tool-result':'2023-11','no-tool':'2023-11','nested-arguments':'2023-11','unicode':'2023-11','choice-auto':'2023-11','no-tools-given':'2023-11','tool-name':'2023-11','strict':'2024-08','result-parts':'2023-11'}
cells={}; per=[]
for f in sorted(glob.glob('results/v3-*.json')):
    run=os.path.basename(f)[3:-5]
    # Skip the OpenAI reference runs and the patched mlx-lm build (case study only).
    if 'pr2116' in run or run.startswith('openai-'): continue
    srv=next(v for k,v in SERVER.items() if run.startswith(k+'-')); model=run[len(next(k for k in SERVER if run.startswith(k+'-')))+1:]
    for x in json.load(open(f))['results']:
        sp=[p['text'] for p in x.get('problems',[]) if p['kind']=='server']
        if sp:
            c=sorted({cat(t) for t in sp},key='BCSR'.index)[0]
            per.append((srv,model,x['id'],c,sp[0][:80]))
import sys
excl_harmony=[p for p in per if not (p[0]=='mlx-lm' and p[1]=='gpt-oss-20b')]
for name,P in [('all',per),('excl mlx gpt-oss',excl_harmony)]:
    cc=collections.Counter(p[3] for p in P); print(name,len(P),dict(cc))
    core=[p for p in P if AGE[p[2]][:4] in ('2023','2024') and not AGE[p[2]].startswith('dep')]
    print('  core(2023-24):',len(core),dict(collections.Counter(p[3] for p in core)))
# server x check matrix (worst over models), excluding mlx gpt-oss
M=collections.defaultdict(dict)
for s,m,ck,c,_ in excl_harmony:
    prev=M[ck].get(s); M[ck][s]=c if prev is None or 'BCSR'.index(c)<'BCSR'.index(prev) else prev
servers=['llama.cpp','LM Studio','mlx-lm','Ollama','SGLang','vLLM']
print('\ncheck'.ljust(20),'age'.ljust(12),' '.join(s[:9].ljust(9) for s in servers))
for ck in sorted(M,key=lambda k:AGE[k]):
    print(ck.ljust(19),AGE[ck].ljust(12),' '.join(M[ck].get(s,'.').ljust(9) for s in servers))
json.dump({'per':per,'matrix':M},open('taxonomy.json','w'),indent=1)
