// 3단계 번역 평가: 동일한 원자의 고전 명제식 둘을 비교합니다. 결론 계산, LLM, 전체 스키마 검사 기능은 없습니다.
// 실행: node check-translation.mjs --self-test
// 사용: import {compareProp} from "./check-translation.mjs"; compareProp(gold, pred, ["subin", "jihyeon"])
// 식 null/미등록 원자/범위 밖 입력은 예외입니다. 호출자는 invalid로 집계하고 전체 분모에서 빼지 마십시오.
// 양화·산술·전언 정책·출처는 이 함수로 채점하지 않습니다.

export function compareProp(gold, predicted, symbols) {
  if (!Array.isArray(symbols) || symbols.length > 12 || new Set(symbols).size !== symbols.length ||
      symbols.some(x => typeof x !== 'string')) throw Error('서로 다른 원자 이름 12개 이하가 필요합니다.');

  function build(t) {
    if (!t || typeof t !== 'object') throw Error('형식이 없는 식입니다.');
    switch (t.tag) {
      case 'atom': {
        const i = symbols.indexOf(t.key);
        if (i < 0) throw Error('미등록 원자: ' + String(t.key));
        return mask => Boolean((mask >> i) & 1);
      }
      case 'not': { const a = build(t.arg); return m => !a(m); }
      case 'imp': { const a = build(t.if), b = build(t.then); return m => !a(m) || b(m); }
      case 'iff': { const a = build(t.left), b = build(t.right); return m => a(m) === b(m); }
      case 'and':
      case 'or': {
        if (!Array.isArray(t.args) || t.args.length < 2) throw Error('and/or의 인자는 2개 이상이어야 합니다.');
        const xs = t.args.map(build);
        return t.tag === 'and' ? m => xs.every(f => f(m)) : m => xs.some(f => f(m));
      }
      default: throw Error('미지원 연산: ' + String(t.tag));
    }
  }
  const a = build(gold), b = build(predicted), total = 2 ** symbols.length;
  for (let m = 0; m < total; m++) {
    if (a(m) !== b(m)) {
      const row = Object.fromEntries(symbols.map((k,i) => [k, Boolean((m >> i) & 1)]));
      return {equivalent:false, counterexample:row, gold:a(m), predicted:b(m)};
    }
  }
  return {equivalent:true, assignments:total};
}

function selfTest() {
  const atom = key => ({tag:'atom', key});
  const imp = (a,b) => ({tag:'imp', if:a, then:b});
  const and = (...args) => ({tag:'and', args});
  const not = arg => ({tag:'not', arg});
  const names = ['subin','jihyeon','junho','prof'];
  const [s,j,h,p] = names.map(atom);
  const pairs = [
    ['순서만 다른 논리곱', imp(and(j,s),h), imp(and(s,j),h), true],
    ['함의 방향 반전', imp(s,j), imp(j,s), false],
    ['양방향으로 강화', imp(s,j), {tag:'iff',left:s,right:j}, false],
    ['교수 부정 소실', imp(not(p),s), imp(p,s), false],
    ['사람을 잘못 대입', imp(s,j), imp(s,h), false],
  ];
  return pairs.map(([name,g,h,wanted]) => {
    const out = compareProp(g,h,names);
    if (out.equivalent !== wanted) throw Error('자체시험 실패: ' + name);
    return {name,...out};
  });
}

if (process.argv.includes('--self-test')) console.log(JSON.stringify(selfTest(), null, 2));
