"""Scan all explain_kid files: technical words used without a plain-words explanation in brackets right after the first use."""
import json, glob, re, collections
TERMS = ['下标', '索引', '遍历', '递归', '指针', '节点', '迭代', '初始化', '变量', '参数', '返回值', '布尔', '整除', '取模',
         '实例', '对象', '键值', '哈希', '复杂度', '时间复杂', '空间复杂', 'DFS', 'BFS', '动态规划', '回溯', '贪心', '前缀和', '拓扑']
unexpl = collections.Counter(); files = glob.glob('explain_kid/*.json'); lens = []
for f in files:
    j = json.load(open(f, encoding='utf-8'))
    text = j['idea'] + ' ' + ' '.join(j['lines'][k] for k in sorted(j['lines'], key=int))
    lens += [len(v) for v in j['lines'].values()]
    for t in TERMS:
        i = text.find(t)
        if i >= 0 and not re.match(r'^.{0,2}[（(]', text[i + len(t):i + len(t) + 4]):
            unexpl[t] += 1
print('files', len(files), '| avg line length %.0f, max %d' % (sum(lens) / max(1, len(lens)), max(lens or [0])))
print('first use NOT followed by a bracket explanation (files):', dict(unexpl.most_common()))
