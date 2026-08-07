import json
import re
from pathlib import Path
import sys

from core.config import Settings
from app.database import Database
from app.models import QueryResult
from app.result_evaluation import ResultComparator

def stored_result(record: dict) -> QueryResult:
    value = record['result']
    return QueryResult(
        columns=value['columns'],
        rows=value['rows'],
        row_count=value['row_count'],
        truncated=False,
    )

def main():
    root = Path(r"C:\Users\Rahul\Desktop\Kea Data")
    ref_path = root / "relational-datasets" / "evaluation" / "reference_answers_20260802.json"
    gen_path = root / "src" / "output" / "sql_evaluation_150.json"
    
    with open(ref_path, encoding='utf-8') as f:
        references = json.load(f)
        
    with open(gen_path, encoding='utf-8') as f:
        generated = json.load(f)
        
    ref_dict = {r['id']: r for r in references}
    
    settings = Settings()
    database = Database(settings)
    comparator = ResultComparator()
    
    total = 0
    passed = 0
    failed = 0
    errors = 0
    results_by_mode = {}
    
    print("Starting evaluation...")
    
    for gen_record in generated['results']:
        if not gen_record.get('sql'):
            continue
            
        qid = gen_record['id']
        if qid not in ref_dict:
            continue
            
        ref_record = ref_dict[qid]
        sql = gen_record['sql']
        if gen_record.get('execution_blocked_reason'):
            total += 1
            errors += 1
            print(f"[{qid}] ERROR (BLOCKED): {gen_record['execution_blocked_reason']}")
            results_by_mode['blocked'] = results_by_mode.get('blocked', 0) + 1
            continue
            
        try:
            actual = database.explain_and_execute_all(sql)
            ref_res = stored_result(ref_record)
            
            allow_ties = ref_record['category'] == 'ranking' or bool(
                re.search(r'\b(?:top|bottom|highest|lowest|most|least|rank)\b', ref_record['question'], re.IGNORECASE)
            )
            
            comparison = comparator.compare(ref_res, actual, allow_tied_rankings=allow_ties)
            
            total += 1
            if comparison.matched:
                passed += 1
            else:
                failed += 1
                
            mode = comparison.mode
            results_by_mode[mode] = results_by_mode.get(mode, 0) + 1
            
            print(f"[{qid}] {mode}: {'PASSED' if comparison.matched else 'FAILED'}")
            if not comparison.matched:
                print(f"  Details: {comparison.details}")
                
        except Exception as e:
            total += 1
            errors += 1
            print(f"[{qid}] ERROR: {e}")
            results_by_mode['runtime_error'] = results_by_mode.get('runtime_error', 0) + 1
            
    print("\n" + "="*50)
    print("FINAL ACCURACY REPORT")
    print("="*50)
    print(f"Total Evaluated: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print(f"Runtime Errors: {errors}")
    if total > 0:
        print(f"Accuracy: {passed/total * 100:.2f}%")
        
    print("\nComparison Modes:")
    for mode, count in results_by_mode.items():
        print(f"  {mode}: {count}")

if __name__ == '__main__':
    main()
