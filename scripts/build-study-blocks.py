"""Build the original-run chapter directory from source code and recorded steps."""
import argparse
import ast
import base64
import gzip
import itertools
import json
from pathlib import Path
import re
import zlib


DIST = Path(__file__).resolve().parents[1] / 'dist'
OUTPUT = DIST / 'study-blocks.js'
TAGS = {'nc', 'carl', 'ext'}
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)
LOOPS = (ast.For, ast.AsyncFor, ast.While)
ACTION = re.compile(r'^(?:先|再|把|用|从|按|将|沿|取|算|查|看|找|准备|记录|记下|记住|更新|收下|拿|读取|检查|如果|每|只|遇到|挑|留下|放|去掉|删掉|比较|试试|拼|加|减|移动|选|交出|返回)')
SYNTAX = re.compile(r'^(?:定义|类型|说明|写法|LeetCode|Python|时间复杂度|注意|比如|例如|例子|这是|意思是|表示|等于|先说写法|这一行|这里)')
METHOD_NAMES = {
    '__init__': '准备要用的数据',
    'insert': '放入新内容', 'search': '检查能不能找到',
    'startsWith': '检查开头', 'addWord': '把词存起来',
    'get': '查找并取出', 'put': '存入新卡片', 'remove': '移走这张卡片',
    'encode': '把数据写成一串', 'decode': '把数据一项项读回来',
    'serialize': '把树写成一串', 'deserialize': '把树搭回来',
    'addRange': '盖上新的一段', 'removeRange': '揭掉这一段',
    'queryRange': '检查这一段有没有盖全',
    'addElement': '把新牌放进队伍', 'calculateMKAverage': '拿开两端再算平均',
    'push': '把新牌放进去', 'pop': '拿出一张牌', 'peek': '看一眼下一张',
    'next': '取出下一个', 'hasNext': '检查后面还有没有',
    'find': '沿线找到组长', 'union': '把两组接在一起',
}


def unpack(matcher, raw):
    return base64.b64decode(re.search(matcher, raw)[1])


def original_questions():
    html = (DIST / 'index.html').read_text()
    catalog = [
        unpack(r'id="nc-data" data-z="gzip">([^<]+)', html),
        unpack(r'"([\w+/=]+)"', (DIST / 'zt/question-catalog.js').read_text()),
    ]
    dictionary = unpack(r'id="nc-zdict">([^<]+)', html)
    chunks = {}
    for question in itertools.chain.from_iterable(json.loads(gzip.decompress(blob)) for blob in catalog):
        if question.get('src', 'nc') not in TAGS:
            continue
        offset, length, _, name = question['z']
        if name not in chunks:
            raw = (DIST / 'zt/details' / (name + '.js')).read_text()
            chunks[name] = unpack(r',\s*"([^"]+)"', raw)
        inflater = zlib.decompressobj(-15, zdict=dictionary)
        payload = chunks[name][offset:offset+length]
        yield question, json.loads(inflater.decompress(payload) + inflater.flush())


def recorded_lines(trace, lines):
    """Use the line shown beside the player, including its final return."""
    steps = trace['steps']
    for i, step in enumerate(steps):
        performed = step.get('ran', steps[i-1].get('l', 0) if i else 0)
        following = step.get('l', 0)
        if (i == len(steps)-1 and not trace.get('trunc') and following > 0
                and following <= len(lines) and re.match(r'^\s*return\b', lines[following-1])):
            current = following
        elif performed and 0 < performed <= len(lines) and lines[performed-1].strip():
            current = performed
        else:
            current = following
        if current and 0 < current <= len(lines) and lines[current-1].strip():
            yield current


def source_structure(code):
    statements = {}
    functions = {}
    try:
        root = ast.parse(code)
    except SyntaxError:
        return statements, functions
    for node in ast.walk(root):
        if isinstance(node, ast.stmt):
            statements.setdefault(node.lineno, node)
        if isinstance(node, FUNCTIONS) and node.body:
            first = node.body[0]
            if isinstance(first, ast.Expr) and isinstance(first.value, ast.Constant) and isinstance(first.value.value, str) and len(node.body) > 1:
                first = node.body[1]
            functions[first.lineno] = node.name
    return statements, functions


def boundary_scores(lines, anchors, statements, functions):
    scores = {}
    for i, n in enumerate(anchors):
        node = statements.get(n)
        previous = anchors[i-1] if i else n
        current_indent = len(lines[n-1]) - len(lines[n-1].lstrip())
        previous_indent = len(lines[previous-1]) - len(lines[previous-1].lstrip())
        score = 0
        if n in functions:
            score += 7
        if n > 1 and not lines[n-2].strip():
            score += 3
        if current_indent < previous_indent:
            score += 2
        if isinstance(node, LOOPS):
            score += 3
        elif isinstance(node, ast.Return) and current_indent <= 8:
            score += 5
        elif isinstance(node, ast.If):
            score += 1
        if not node and not re.match(r'^\s*(?:else|elif|except|finally)\b', lines[n-1]):
            score -= 4
        scores[n] = score
    return scores


def choose_starts(anchors, statements, functions, scores, operations):
    count = len(anchors)
    if count == 1:
        return anchors[:]
    methods = [i for i, n in enumerate(anchors) if n in functions]
    boundaries = methods if operations and len(methods) <= 7 else []
    preferred = min(count, 8, max(3 if count >= 7 else 2, (count+5)//6, min(len(methods),7)))
    average = count / preferred
    prior = {0: (0, [])}
    for k in range(preferred):
        current = {}
        for end in range(k+1, count-(preferred-k-1)+1):
            options = []
            for first, (cost, starts) in prior.items():
                if first >= end:
                    continue
                if any(first < boundary < end for boundary in boundaries):
                    continue
                length = end - first
                single = length == 1 and not isinstance(statements.get(anchors[first]), ast.Return)
                balance = 3 * ((length-average)/average)**2
                options.append((cost+balance+single*1.9-(scores[anchors[first]] if first else 0)/2.5,
                                starts + [anchors[first]]))
            if options:
                current[end] = min(options, key=lambda option: option[0])
        prior = current
    return prior[count][1]


def short_candidates(note):
    if not isinstance(note, str):
        return []
    note = re.sub(r'`([^\n`]+)`', r'\1', note).lstrip('…·，。 ')
    phrases = re.split(r'[。；;！!？\n]', note)
    labels = []
    for phrase in phrases[:4]:
        options = [phrase.strip('…·，。 ')]
        if '：' in phrase:
            options.append(phrase.rsplit('：', 1)[-1].strip())
        for text in options:
            text = re.sub(r'[（(][^()（）]*[)）]', '', text).strip('…，。 ：:')
            if len(text)>23:
                text = re.split(r'[，、，；]', text)[0].strip()
            if (5<=len(text)<=24 and re.search(r'[\u3400-\u9fff]', text) and not SYNTAX.match(text)
                    and ACTION.match(text) and not re.search(r'这一行|那一行|前面说的|上面讲过|就是[ +*/=]|（$', text)):
                if text.startswith('如果') and '就' not in text:
                    continue
                labels.append(text)
    return labels


def title_for(first, end, notes, lines, statements, functions, start_position):
    if first in functions and functions[first] in METHOD_NAMES:
        return METHOD_NAMES[functions[first]], first
    live = [n for n in range(first, end+1) if n in statements]
    if live and all(isinstance(statements.get(n), ast.Return) for n in live):
        return '交出这一题的答案', live[-1]
    options = []
    for n in live:
        node = statements[n]
        compact = lines[n-1].strip()
        if isinstance(node, (*FUNCTIONS, ast.ClassDef, ast.Import, ast.ImportFrom)):
            continue
        weight = 0
        if isinstance(node, (ast.For, ast.While, ast.If)):
            weight += 2
        if '.append(' in compact or '.add(' in compact or '.pop(' in compact or '+=' in compact:
            weight += 2
        if isinstance(node, ast.Return):
            weight -= 3
        if len(live)>1 and compact.endswith((' = 0',' = []',' = {}')):
            weight -= 2 if start_position else 0
        for k, text in enumerate(short_candidates(notes[n-1] if n<=len(notes) else '')):
            options.append((weight - .17*(n-first) - .3*k, text, n))
    if options:
        _, title, line = max(options)
        return title, line

    source = '\n'.join(lines[first-1:end])
    rules = [
        (r'\b(?:left|lo|low)\s*=.*\n\s*(?:right|hi|high)\s*=', '摆好左右两个位置'),
        (r'\b(?:queue|waiting)\b.*\.(?:append|popleft)\(', '沿队伍逐个查看'),
        (r'\b(?:appendleft|popleft)\(', '从队首拿出下一项'),
        (r'\.(?:sort)\(|\bsorted\(', '先把手里的数据排好'),
        (r'\b(?:seen|visited)\b.*\.(?:add|remove|discard)\(', '更新看过的位置'),
        (r'\b(?:heapq\.)?(?:heappush|heappop)\(', '移进或拿出一个候选项'),
        (r'\b(?:left|right|slow|fast|lo|hi)\s*[+\-]?=', '比较后移动手指的位置'),
        (r'\b(?:res|answer|result|ans)\.(?:append|extend)\(', '把找到的内容收进答案'),
        (r'\b(?:total|count|ways|answer|result|ans|res)\s*[+\-]=', '更新已经记下的结果'),
        (r'\b(?:return|yield)\b', '判断什么时候交出结果'),
        (r'\b(?:while|for)\b', '按顺序逐个处理'),
        (r'\bif\b', '检查这一关的条件'),
        (r'=\s*(?:\[\]|\{\}|set\(\)|deque\(\))', '准备装数据的空盒'),
    ]
    for pattern, label in rules:
        if re.search(pattern, source):
            return label, first
    return ('准备例子里的初始数据' if not start_position else '更新这一段的记录'), first


def authored_chunks(authored, lines, anchors):
    if not authored or not authored.get('b'):
        return None
    original = authored['b']
    if not all(block.get('n') and all(
        0 < n <= len(lines) and lines[n-1].strip() == text.strip()
        for n, text in zip(block['n'], block['c'].split('\n'))) for block in original):
        return None
    starts = [block['n'][0] for block in original]
    if starts != sorted(set(starts)):
        return None
    output = []
    for i, block in enumerate(original):
        first = starts[i]
        end = starts[i+1]-1 if i+1<len(starts) else len(lines)
        if not any(first<=n<=end for n in anchors):
            if not output:
                return None
            # An unvisited branch stays readable inside its preceding chapter.
            output[-1][1] = end
            output[-1][3] = (output[-1][3] + ' ' + (block.get('w') or '')).strip()
            continue
        output.append([first, end, block['t'], block.get('w') or '', bool(block.get('k'))])
    return output


def chapters_for(code, detail, authored):
    lines = code.split('\n')
    anchors = sorted(set(recorded_lines(detail['tr'], lines)))
    assert anchors, 'Recording must contain at least one visible source line'
    chapters = authored_chunks(authored, lines, anchors)
    if chapters is None:
        statements, functions = source_structure(code)
        scores = boundary_scores(lines, anchors, statements, functions)
        starts = choose_starts(anchors, statements, functions, scores, detail['tr'].get('ops'))
        chapters = []
        used = set()
        for i, first in enumerate(starts):
            end = starts[i+1]-1 if i+1<len(starts) else len(lines)
            title, note = title_for(first, end, detail.get('ex') or [], lines, statements, functions, i)
            if title in used:
                # Keep similarly named stages distinguishable without inventing a different action.
                title += '（第 ' + str(first) + ' 行）'
            used.add(title)
            chapters.append([first, end, title, note])
    assert all(any(start<=line<=end for line in anchors) for start,end,*_ in chapters)
    assert all(chapters[i-1][1]+1==row[0] for i,row in enumerate(chapters) if i) and chapters[-1][1]==len(lines)
    return chapters


def build():
    plans = {}
    totals = {tag:[0,0,0] for tag in sorted(TAGS)}
    for question, detail in original_questions():
        topic = question['id']
        versions = {}
        for i, (solution, info) in enumerate(zip(question['sols'], detail['s'])):
            if not info.get('tr', {}).get('steps'):
                continue
            versions[str(i)] = chapters_for(solution['c'], info, question.get('blocks'))
        assert versions, topic
        by_preference = sorted(enumerate(question['sols']), key=lambda entry:
                               (bool(entry[1].get('preferred')), (entry[1].get('d2') or '')+(entry[1].get('d') or '')),
                               reverse=True)
        preferred = str(by_preference[0][0])
        assert preferred in versions, topic
        plans[topic] = versions
        count = totals[question.get('src', 'nc')]
        count[0] += 1
        count[1] += len(versions)
        count[2] += sum(len(group) for group in versions.values())
    return 'window.NCStudyBlocks = ' + json.dumps(plans, separators=(',', ':'), ensure_ascii=False) + ';\n', totals


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true', help='Check that the bundled directories are up to date')
    command = parser.parse_args()
    output, totals = build()
    if command.check:
        if not OUTPUT.is_file() or OUTPUT.read_text() != output:
            parser.error('study-blocks.js is out of date')
    else:
        OUTPUT.write_text(output)
    print('Questions, recorded solutions, and chapters:', totals)
