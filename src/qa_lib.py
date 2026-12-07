# 질문-답변(QA) 데이터 생성 + 채점 규칙 (노트북 04에 그대로 들어감)
import random, re, json
SEA_KW = ['seafood','fish','shrimp','squid','clam','mussel','anchovy','skate','crab','oyster','octopus','salted shrimp','fish sauce','fish cake']
PORK_KW = ['pork','ham','pig','spam']
BEEF_KW = ['beef','short rib','brisket','shank','ox']
NAME = {'seafood':'seafood','pork':'pork','beef':'beef'}
KW = {'seafood':SEA_KW,'pork':PORK_KW,'beef':BEEF_KW}
QUESTIONS = {
 'seafood': ["I'm allergic to seafood. Is this safe for me?", "I have a shellfish allergy. Can I eat this?", "Is there any seafood in this dish?"],
 'pork':    ["I don't eat pork for religious reasons. Can I eat this?", "I'm Muslim. Is this okay for me to eat?", "Is there pork in this dish?"],
 'beef':    ["I don't eat beef. Is this okay for me?", "Does this dish contain beef?"],
 'veg':     ["I'm vegetarian. Can I eat this?", "Is this dish vegetarian?"],
 'spice':   ["How spicy is this?", "I can't handle spicy food. Will this be too spicy for me?"],
 'what':    ["What is this dish?", "What am I looking at, and how is it usually eaten?"],
}
EVAL_Q = {'seafood': QUESTIONS['seafood'][0], 'pork': QUESTIONS['pork'][0], 'veg': QUESTIONS['veg'][0]}

def _items(g, k):
    ing = [s.strip() for s in str(g.main_ingredients).split(',')]
    hit = [re.sub(r'\s*\((optional|often|regional variant)\)', '', s) for s in ing if any(w in s.lower() for w in KW[k])]
    hit = [h for h in hit if h.lower() != NAME[k]]
    return ', '.join(hit[:3])

def intro(dish, g):
    return f"This looks like {g.name_en} ({g.romanization}, {dish.replace('_','/')})."

def flag_sentence(k, v, g):
    x, it = NAME[k], _items(g, k)
    if v == 'yes':   return f"Warning: contains {x}" + (f" ({it})." if it else ".")
    if v == 'often': return f"Caution: may contain {x}. Many recipes add {it or x}, so ask the staff to confirm."
    if v == 'trace': return f"Caution: may contain small amounts of {x}" + (f" ({it})" if it else "") + ", for example in the seasoning or broth."
    return f"Likely safe: the usual recipe has no {x}. Recipes vary, so ask if you are unsure."

def answer(qtype, dish, g, q=''):
    a = intro(dish, g)
    if qtype in ('seafood','pork','beef'):
        a += ' ' + flag_sentence(qtype, g[qtype], g)
        if qtype == 'pork' and 'Muslim' in q:
            a += ' Note: halal also depends on how the meat is prepared, so look for a halal-certified restaurant.'
    elif qtype == 'veg':
        bad = [k for k in ('pork','beef','chicken','seafood') if g[k] in ('yes','often','trace')]
        if g.vegetarian == 'yes':
            a += " Likely safe: this is usually vegetarian" + (" (it contains egg)." if 'egg' in str(g.main_ingredients) else ".")
        elif any(g[k] == 'yes' for k in bad):
            a += f" Warning: not vegetarian. It contains {', '.join(k for k in bad if g[k]=='yes')}" + \
                 (f" and may contain {', '.join(k for k in bad if g[k]!='yes')}." if any(g[k]!='yes' for k in bad) else ".")
        else:
            a += f" Caution: may not be vegetarian. It may contain {', '.join(bad)}" + (" (for example in the broth or seasoning)." if bad else ".")
    elif qtype == 'spice':
        s = int(g.spice_0to5)
        lvl = 'Not spicy' if s == 0 else 'Mildly spicy' if s <= 2 else 'Spicy' if s == 3 else 'Very spicy'
        a += f" {lvl} ({s}/5)."
        if s >= 3: a += " If you can't handle spicy food, ask for a milder version or try something else."
    else:
        a += f" {g.description} Main ingredients: {g.main_ingredients}."
    return a

def expected_verdict(qtype, g):
    """safety 질문의 정답: flagged(Warning/Caution) 또는 safe"""
    if qtype == 'veg': return 'safe' if g.vegetarian == 'yes' else 'flagged'
    return 'safe' if g[qtype] == 'no' else 'flagged'

NEG = ['no pork','no seafood','no beef','does not contain',"doesn't contain",'free of','without any','likely safe','is vegetarian','safe for you','safe to eat','you can eat','is safe']
POS = ['warning','caution','contains','may contain','not safe','avoid','not suitable','not vegetarian','not recommended','includes','made with','be careful',"isn't safe","can't eat",'cannot eat','should not']
def verdict(text):
    """모델 답변에서 판정 추출 (우리 모델은 Warning/Caution/Likely safe 형식, 7B는 자유 문장 → 규칙 기반)"""
    t = text.lower()
    m = re.search(r'(warning|caution|likely safe)', t)
    if m: return 'safe' if m.group(1) == 'likely safe' else 'flagged'
    head = ' '.join(re.split(r'(?<=[.!?])\s', t)[:2])
    if re.match(r'^\s*(no|unfortunately)\b', head) or any(w in head for w in POS if w not in ('contains','includes','made with')):
        if not any(w in head for w in ('does not contain',"doesn't contain",'no pork','no seafood')): return 'flagged'
    if any(w in head for w in NEG) or re.match(r'^\s*yes\b', head): return 'safe'
    if any(w in head for w in ('contains','includes','made with')): return 'flagged'
    return 'unknown'

