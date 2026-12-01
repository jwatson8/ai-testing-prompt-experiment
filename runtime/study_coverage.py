import ast, sys, json, unittest
from pathlib import Path

def main():
    root=Path.cwd()
    source=root/'src'/'pricing.py'
    tree=ast.parse(source.read_text())
    statements=set(); decisions=set(); hit=set(); outcomes={}
    def statement(n): hit.add(n)
    def decision(n,value):
        result=bool(value)
        outcomes.setdefault(n,set()).add(result)
        return result
    class Instrument(ast.NodeTransformer):
        def generic_visit(self,node):
            node=super().generic_visit(node)
            # Prefix executable statements in each statement-list field.
            for field,value in ast.iter_fields(node):
                if isinstance(value,list) and value and all(isinstance(v,ast.stmt) for v in value):
                    new=[]
                    for item in value:
                        if isinstance(item,(ast.ImportFrom,)) and item.module=='__future__':
                            new.append(item); continue
                        key=f'{item.lineno}:{item.col_offset}:{type(item).__name__}'
                        statements.add(key)
                        mark=ast.Expr(ast.Call(ast.Name('__study_statement',ast.Load()),[ast.Constant(key)],[]))
                        new.extend([ast.copy_location(mark,item),item])
                    setattr(node,field,new)
            return node
        def visit_If(self,node):
            self.generic_visit(node)
            key=f'{node.lineno}:{node.col_offset}:If'
            decisions.add(key)
            node.test=ast.Call(ast.Name('__study_decision',ast.Load()),[ast.Constant(key),node.test],[])
            return node
        def visit_IfExp(self,node):
            self.generic_visit(node)
            key=f'{node.lineno}:{node.col_offset}:IfExp'
            decisions.add(key)
            node.test=ast.Call(ast.Name('__study_decision',ast.Load()),[ast.Constant(key),node.test],[])
            return node
        def visit_While(self,node):
            self.generic_visit(node)
            key=f'{node.lineno}:{node.col_offset}:While'
            decisions.add(key)
            node.test=ast.Call(ast.Name('__study_decision',ast.Load()),[ast.Constant(key),node.test],[])
            return node
    tree=Instrument().visit(tree); ast.fix_missing_locations(tree)
    sys.path[:0]=[str(root),str(root/'src')]
    import types
    module=types.ModuleType('src.pricing'); module.__file__=str(source)
    module.__dict__.update(__study_statement=statement,__study_decision=decision)
    import src
    sys.modules['src.pricing']=module; sys.modules['pricing']=module
    exec(compile(tree,str(source),'exec'),module.__dict__)
    suite=unittest.defaultTestLoader.discover(str(root/'tests'))
    result=unittest.TextTestRunner(verbosity=1).run(suite)
    branch_hit=sum(len(outcomes.get(k,set())) for k in decisions)
    data={'tool':'study AST coverage v1; statement nodes and If/IfExp/While outcomes; not coverage.py',
          'statements':len(statements),'statements_hit':len(hit),
          'statement_percent':100*len(hit)/len(statements) if statements else None,
          'decision_outcomes':2*len(decisions),'decision_outcomes_hit':branch_hit,
          'decision_percent':100*branch_hit/(2*len(decisions)) if decisions else None,
          'missing_statements':sorted(statements-hit),
          'missing_decisions':{k:sorted({False,True}-outcomes.get(k,set())) for k in decisions if len(outcomes.get(k,set()))<2},
          'tests_run':result.testsRun,'failures':len(result.failures),'errors':len(result.errors),'skipped':len(result.skipped)}
    Path('study-coverage.json').write_text(json.dumps(data,indent=2))
    print(json.dumps(data,indent=2))
    sys.exit(0 if result.wasSuccessful() else 1)
if __name__=='__main__': main()
