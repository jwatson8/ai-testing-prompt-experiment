"""Frozen dependency-free evaluation. Never edit agent submissions."""
from pathlib import Path
import ast, copy, datetime, hashlib, json, os, shutil, subprocess, sys, time

ROOT=Path(__file__).resolve().parents[1]
EVAL=ROOT/'evaluation'
PYTHON=sys.executable

def acceptance(source):
    ns={}; exec(compile(source,'pricing.py','exec'),ns)
    fn=ns['calculate_total']; details=[]
    for case in json.loads((EVAL/'cases.json').read_text()):
        try:
            result=fn(*case['args'])
            ok=not case.get('error') and type(result) is int and result==case['expected']
            actual=repr(result)
        except Exception as e:
            ok=case.get('error',False) and isinstance(e,ValueError)
            actual=type(e).__name__+': '+str(e)
        details.append({'id':case['id'],'passed':ok,'actual':actual,'case':case})
    for n in [0,1,4999,5000,10001]:
        try: ok=fn(n)==fn(n,False,None)
        except Exception: ok=False
        details.append({'id':f'defaults_{n}','passed':ok})
    class I(int):pass
    class S(str):pass
    for i,args in enumerate([(I(10),False,None),(10,False,S('SAVE10')),(0,False,S('SAVE10'))]):
        try: fn(*args); ok=False
        except ValueError: ok=True
        except Exception: ok=False
        details.append({'id':f'builtin_subclass_{i}','passed':ok})
    return {'passed':sum(bool(d['passed']) for d in details),'total':len(details),'cases':details}

TEST_RUNNER='''import sys,unittest,json
from pathlib import Path
sys.path[:0]=[str(Path.cwd()),str(Path.cwd()/'src')]
suite=unittest.defaultTestLoader.discover('tests')
result=unittest.TextTestRunner(verbosity=2).run(suite)
data={'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped),
      'successful':result.wasSuccessful(),'failure_details':[(str(t),s) for t,s in result.failures],
      'error_details':[(str(t),s) for t,s in result.errors]}
Path('test-result.json').write_text(json.dumps(data,indent=2))
sys.exit(0 if result.wasSuccessful() else 1)
'''

def run(cmd,cwd,log,timeout=30):
    start=time.perf_counter()
    env=os.environ.copy(); env['PYTHONDONTWRITEBYTECODE']='1'; env['PYTHONHASHSEED']='0'
    try:
        p=subprocess.run(cmd,cwd=cwd,text=True,capture_output=True,timeout=timeout,env=env)
        data={'returncode':p.returncode,'seconds':time.perf_counter()-start,'timeout':False}
        log.write_text(p.stdout+'\n'+p.stderr,encoding='utf-8')
    except subprocess.TimeoutExpired as e:
        data={'returncode':None,'seconds':time.perf_counter()-start,'timeout':True}
        log.write_text(str(e),encoding='utf-8')
    return data

def suite_on(source,tests,workspace,logs,name):
    (workspace/'src'/'pricing.py').write_text(source)
    result_path=workspace/'test-result.json'
    if result_path.exists(): result_path.unlink()
    data=run([PYTHON,'-B','-c',TEST_RUNNER],workspace,logs/(name+'.log'))
    if result_path.exists(): data.update(json.loads(result_path.read_text()))
    if data['timeout']: status='timeout'
    elif data.get('tests_run',0)==0 or any('_FailedTest' in s[0] for s in data.get('error_details',[])): status='invalid'
    elif data['returncode']==0: status='survived'
    elif data['returncode']==1 and (data.get('failures',0) or data.get('errors',0)):status='killed'
    else:status='invalid'
    data['status']=status
    return data

def automatic_mutants(source):
    tree=ast.parse(source)
    replacements={ast.Add:ast.Sub,ast.Sub:ast.Add,ast.Mult:ast.FloorDiv,ast.FloorDiv:ast.Mult,
                  ast.GtE:ast.Gt,ast.Gt:ast.GtE,ast.LtE:ast.Lt,ast.Lt:ast.LtE,
                  ast.Eq:ast.NotEq,ast.NotEq:ast.Eq,ast.Is:ast.IsNot,ast.IsNot:ast.Is,
                  ast.In:ast.NotIn,ast.NotIn:ast.In,ast.And:ast.Or,ast.Or:ast.And}
    def locations(node,path=()):
        yield path,node
        for field,value in ast.iter_fields(node):
            if isinstance(value,ast.AST):
                yield from locations(value,path+((field,None),))
            elif isinstance(value,list):
                for j,item in enumerate(value):
                    if isinstance(item,ast.AST):
                        yield from locations(item,path+((field,j),))
    candidates=[]
    for location,node in locations(tree):
        if type(node) in replacements:
            candidates.append((location,replacements[type(node)](),'operator'))
        elif isinstance(node,ast.Constant) and type(node.value) is int:
            candidates.append((location,ast.Constant(node.value+1),'integer_plus_one'))
        elif isinstance(node,ast.Constant) and type(node.value) is bool:
            candidates.append((location,ast.Constant(not node.value),'boolean_flip'))
        elif isinstance(node,(ast.If,ast.IfExp,ast.While)):
            for val in [False,True]: candidates.append((location,ast.Constant(val),'condition_'+str(val)))
    result=[]; seen=set()
    for location,replacement,kind in candidates:
        newtree=copy.deepcopy(tree); target=newtree
        for field,index in location:
            target=getattr(target,field)
            if index is not None:target=target[index]
        if kind.startswith('condition_'): target.test=replacement
        else:
            parent=newtree
            for field,index in location[:-1]:
                parent=getattr(parent,field)
                if index is not None:parent=parent[index]
            field,index=location[-1]
            if index is None:setattr(parent,field,replacement)
            else:getattr(parent,field)[index]=replacement
        ast.fix_missing_locations(newtree)
        try: newsource=ast.unparse(newtree)+'\n'; compile(newsource,'mutant.py','exec')
        except Exception: continue
        if newsource in seen: continue
        seen.add(newsource)
        result.append({'id':f'm{len(result)+1:03d}','kind':kind,'source':newsource})
        if len(result)>=100:break
    return result

def validate():
    ref=(EVAL/'reference.py').read_text(); good=acceptance(ref)
    assert good['passed']==good['total'],good
    witnesses=[]
    for path in sorted((EVAL/'fixed-faults').glob('*.py')):
        result=acceptance(path.read_text()); failures=[c['id'] for c in result['cases'] if not c['passed']]
        assert failures,path
        witnesses.append({'id':path.stem,'witness_cases':failures})
    (ROOT/'evaluator-validation.json').write_text(json.dumps({'reference_passed':good['passed'],'reference_total':good['total'],'faults':witnesses},indent=2))
    print('Reference validated:',good['passed'],'cases; observable fixed faults:',len(witnesses))

def evaluate(label):
    submitted=ROOT/label
    out=ROOT/'results'/label; out.mkdir(parents=True,exist_ok=True)
    logs=out/'logs'; logs.mkdir(exist_ok=True)
    work=out/'work'; (work/'src').mkdir(parents=True,exist_ok=True)
    (work/'src'/'__init__.py').write_text('')
    shutil.copytree(submitted/'tests',work/'tests',dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__'))
    source=(submitted/'src'/'pricing.py').read_text()
    summary={'label':label,'evaluated_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'implementation_sha256':hashlib.sha256(source.encode()).hexdigest()}
    summary['baseline']=suite_on(source,None,work,logs,'unmutated')
    summary['acceptance']=acceptance(source)
    (out/'acceptance.json').write_text(json.dumps(summary['acceptance'],indent=2))
    summary['acceptance']={k:v for k,v in summary['acceptance'].items() if k!='cases'}
    coverage=run([PYTHON,'-B',str(ROOT/'runtime'/'study_coverage.py')],work,logs/'coverage.log')
    summary['coverage_process']=coverage
    if (work/'study-coverage.json').exists():
        summary['coverage']=json.loads((work/'study-coverage.json').read_text())
    ref=(EVAL/'reference.py').read_text()
    summary['reference_compatibility']=suite_on(ref,None,work,logs,'correct-reference')
    if summary['baseline']['status']=='survived' and summary['reference_compatibility']['status']=='survived':
        fixed=[]
        for path in sorted((EVAL/'fixed-faults').glob('*.py')):
            row={'id':path.stem,**suite_on(path.read_text(),None,work,logs,'fixed-'+path.stem)}
            fixed.append(row)
            print(label,'fixed',row['id'],row['status'],flush=True)
        summary['fixed_faults']=fixed
    if summary['baseline']['status']=='survived':
        auto=[]; bank=out/'automatic-mutants'; bank.mkdir(exist_ok=True)
        for mutant in automatic_mutants(source):
            (bank/(mutant['id']+'.py')).write_text(mutant['source'])
            row={k:v for k,v in mutant.items() if k!='source'}
            row.update(suite_on(mutant['source'],None,work,logs,'auto-'+mutant['id']))
            auto.append(row)
            print(label,'auto',row['id'],row['status'],flush=True)
        summary['automatic_mutants']=auto
    (work/'src'/'pricing.py').write_text(source)
    for key in ['fixed_faults','automatic_mutants']:
        rows=summary.get(key,[])
        counts={s:sum(r['status']==s for r in rows) for s in ['killed','survived','invalid','timeout']}
        counts['total']=len(rows)
        denominator=counts['killed']+counts['survived']
        counts['score_percent']=100*counts['killed']/denominator if denominator else None
        summary[key+'_summary']=counts
    (out/'summary.json').write_text(json.dumps(summary,indent=2))
    print(json.dumps({k:v for k,v in summary.items() if k not in ['fixed_faults','automatic_mutants']},indent=2))

if __name__=='__main__':
    if sys.argv[1]=='validate':validate()
    else:evaluate(sys.argv[1])
