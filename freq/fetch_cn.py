"""力扣中文题名: every algorithms problem's Chinese title and number from leetcode.cn's public problem list (GraphQL),
100 at a time, gently. → lc_cn.json {slug: [frontend id, Chinese title, paid only]}"""
import json, time, urllib.request
Q = ('query q($categorySlug: String, $limit: Int, $skip: Int, $filters: QuestionListFilterInput) { problemsetQuestionList(categorySlug: $categorySlug,'
     ' limit: $limit, skip: $skip, filters: $filters) { hasMore total questions { frontendQuestionId titleCn titleSlug paidOnly } } }')
out, skip = {}, 0
while True:
    body = json.dumps({'query': Q, 'variables': {'categorySlug': 'algorithms', 'skip': skip, 'limit': 100, 'filters': {}}}).encode()
    req = urllib.request.Request('https://leetcode.cn/graphql/', data=body, headers={'Content-Type': 'application/json', 'Referer': 'https://leetcode.cn/problemset/'})
    for k in range(5):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=30))['data']['problemsetQuestionList']
            break
        except Exception as e:
            print('retry', skip, e); time.sleep(3 * (k + 1))
    else:
        raise SystemExit('leetcode.cn did not answer at %d' % skip)
    for q in d['questions']:
        out[q['titleSlug']] = [q['frontendQuestionId'], q['titleCn'], q['paidOnly']]
    skip += 100
    if not d['hasMore']:
        break
    time.sleep(0.6)
json.dump(out, open('lc_cn.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('problems', len(out), 'total said', d['total'])
