import re

KEYWORD_PATTERNS = [
    (r'\bTABLE\s+SCAN\b', '🔴 TABLE SCAN'),
    (r'\bTABLE\s+FULL\s+SCAN\b', '🔴 TABLE FULL SCAN'),
    (r'\bTABLE\s+GET\b', '🔴 TABLE GET'),
    (r'\bREMOTE\b', '🔴 REMOTE'),
    (r'\bNESTED\s+LOOP\b', '🔴 NESTED LOOP'),
    (r'\bNESTED\s+LOOP\s+JOIN\b', '🔴 NESTED LOOP JOIN'),
    (r'\bCARTESIAN\b', '🔴 CARTESIAN'),
    (r'\bINDEX\s+FULL\s+SCAN\b', '⚠️ INDEX FULL SCAN'),
    (r'\bINDEX\s+RANGE\s+SCAN\b', '⚠️ INDEX RANGE SCAN'),
    (r'\bSORT\b', '⚠️ SORT'),
    (r'\bHASH\s+JOIN\b', '⚠️ HASH JOIN'),
    (r'\bMERGE\s+JOIN\b', '⚠️ MERGE JOIN'),
    (r'\bSUBPLAN\b', '⚠️ SUBPLAN'),
    (r'\bSUBQUERY\b', '⚠️ SUBQUERY'),
]


def clean_explain_plan(plan: str) -> str:
    """清理 ANSI 颜色代码和表格边框"""
    if not plan:
        return ""

    plan = re.sub(r'\x1b\[[0-9;]*m', '', plan)
    plan = re.sub(r'\x1b\[[0-9;]*[A-HJKSTfhilmnsu]', '', plan)

    border_chars = r'[+\-─│┌┐└┘├┤┬┴┼╔╗╚╝║═]'
    plan = re.sub(border_chars, '', plan)

    plan = re.sub(r'[ \t]{2,}', ' ', plan)
    plan = re.sub(r'\n{3,}', '\n\n', plan)

    return plan.strip()


def highlight_operators(plan: str) -> str:
    """标记关键算子"""
    if not plan:
        return ""

    for pattern, replacement in KEYWORD_PATTERNS:
        plan = re.sub(pattern, replacement, plan, flags=re.IGNORECASE)

    return plan


def clean_ddl(ddl: str) -> str:
    """统一 DDL 分隔符"""
    if not ddl:
        return ""

    ddl = re.sub(r';', ' ||DDL_SPLIT|| ', ddl)
    ddl = re.sub(r'/', ' ||DDL_SPLIT|| ', ddl)
    ddl = re.sub(r'\n{2,}', ' ||DDL_SPLIT|| ', ddl)

    return ddl.strip()


def preprocess(plan: str, ddl: str = "") -> tuple:
    """完整预处理流程"""
    cleaned_plan = clean_explain_plan(plan)
    cleaned_plan = highlight_operators(cleaned_plan)
    cleaned_ddl = clean_ddl(ddl) if ddl else ""
    return cleaned_plan, cleaned_ddl
