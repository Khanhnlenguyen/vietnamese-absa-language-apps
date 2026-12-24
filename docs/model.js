/* Bộ dự đoán chạy hoàn toàn trong trình duyệt.
   Phần chuẩn hóa và sinh đặc trưng phải khớp với src/absa/text.py. */
(function (root) {
  "use strict";
  const TEENCODE = /*TEENCODE*/{"ko": "không", "k": "không", "kh": "không", "kg": "không", "hok": "không", "hông": "không", "hem": "không", "khong": "không", "kông": "không", "đc": "được", "dc": "được", "đk": "được", "duoc": "được", "bik": "biết", "biet": "biết", "bít": "biết", "lm": "làm", "lam": "làm", "ns": "nói", "mik": "mình", "mk": "mình", "mih": "mình", "bn": "bạn", "mn": "mọi người", "mng": "mọi người", "thik": "thích", "thjk": "thích", "iu": "yêu", "rat": "rất", "rât": "rất", "rấc": "rất", "oke": "ok", "oki": "ok", "okie": "ok", "okey": "ok", "okay": "ok", "vs": "với", "lun": "luôn", "luon": "luôn", "qá": "quá", "qa": "quá", "wa": "quá", "bt": "bình thường", "bth": "bình thường", "tv": "tiếng việt", "ứg": "ứng", "ud": "ứng dụng", "ưd": "ứng dụng", "apps": "app", "qc": "quảng cáo", "tks": "cảm ơn", "thanks": "cảm ơn", "nta": "người ta", "hoc": "học", "tot": "tốt"}/*END*/;
  const EMOJI = "\\u{1F300}-\\u{1FAFF}\\u2600-\\u27BF\\u2B50";
  const TOKEN = new RegExp(`[\\p{L}\\p{N}]+|[${EMOJI}]`, "gu");
  const own = (o, k) => (Object.prototype.hasOwnProperty.call(o, k) ? o[k] : undefined);

  /* Mỗi phần tử giữ token gốc và các token chuẩn hóa tương ứng, để tô màu lại câu ban đầu. */
  function segment(text) {
    let s = String(text).normalize("NFC").toLowerCase();
    s = s.replace(/[:=]-?\)+/g, " emosmile ").replace(/[:=]-?\(+/g, " emosad ");
    s = s.replace(/([\p{L}\p{Nl}\p{No}])\1{2,}/gu, "$1");
    return (s.match(TOKEN) || []).map((t) => (own(TEENCODE, t) || t).split(" "));
  }
  const tokenize = (text) => segment(text).flat();

  function features(toks) {
    const out = [];
    for (let n = 1; n <= 3; n++)
      for (let i = 0; i + n <= toks.length; i++) out.push("w:" + toks.slice(i, i + n).join(" "));
    for (const tok of toks) {
      const p = ["_", ...Array.from(tok), "_"];
      for (let n = 2; n <= 4; n++)
        for (let i = 0; i + n <= p.length; i++) out.push("c:" + p.slice(i, i + n).join(""));
    }
    return out;
  }

  function bytes(b64) {
    const bin = atob(b64), u = new Uint8Array(bin.length);
    for (let i = 0; i < bin.length; i++) u[i] = bin.charCodeAt(i);
    return u;
  }

  /* TF-IDF n-gram, một lớp ẩn ReLU, ba đầu ra softmax. */
  function load(raw) {
    const vocab = new Map(raw.vocab.split("\n").map((v, i) => [v, i]));
    const H = raw.embScale.length, K = 6;
    const idf = new Uint16Array(bytes(raw.idf).buffer), emb = new Int8Array(bytes(raw.emb).buffer);
    const head = new Float32Array(bytes(raw.head).buffer);

    function fromTokens(toks) {
      const tf = new Map();
      for (const f of features(toks)) {
        const i = vocab.get(f);
        if (i !== undefined) tf.set(i, (tf.get(i) || 0) + 1);
      }
      const h = new Float64Array(H);
      let norm = 0;
      for (const [i, c] of tf) {
        const v = (1 + Math.log(c)) * idf[i] * raw.idfScale;
        norm += v * v;
        for (let d = 0; d < H; d++) h[d] += v * emb[i * H + d];
      }
      norm = Math.sqrt(norm) || 1;
      for (let d = 0; d < H; d++) h[d] = Math.max(0, (h[d] / norm) * raw.embScale[d] + raw.bias[d]);
      return raw.aspects.map((_, a) => {
        const z = [];
        for (let k = a * K; k < (a + 1) * K; k++) {
          let sum = raw.headBias[k];
          for (let d = 0; d < H; d++) sum += head[k * H + d] * h[d];
          z.push(sum);
        }
        const m = Math.max(...z), e = z.map((q) => Math.exp(q - m)), s = e.reduce((p, q) => p + q, 0);
        return e.map((q) => q / s);
      });
    }

    /* Điểm kỳ vọng khi khía cạnh được nhắc tới. */
    const expected = (p) => p.slice(1).reduce((s, q, i) => s + q * (i + 1), 0) / (1 - p[0] || 1);

    /* `skip` là tập vị trí các từ bị gạch bỏ khỏi câu. */
    function predict(text, skip) {
      const toks = skip && skip.size ? segment(text).filter((_, i) => !skip.has(i)).flat() : tokenize(text);
      const proba = fromTokens(toks);
      return {
        known: toks.length > 0,
        aspects: raw.aspects.map((name, a) => {
          const p = proba[a], five = p.slice(1), known = toks.length > 0, mentioned = known && p[0] < Math.max(...five);
          return {
            name, proba: p, mentioned,
            maybe: known && !mentioned && p[0] < 0.5, // khả năng có nhắc tới quá nửa, nhưng chia nhỏ cho năm mức điểm
            score: five.indexOf(Math.max(...five)) + 1, expected: expected(p),
          };
        }),
      };
    }

    /* Ảnh hưởng của từng từ: điểm kỳ vọng thay đổi bao nhiêu khi bỏ từ đó khỏi câu. */
    function explain(text, a, skip = new Set()) {
      const segs = segment(text), score = (out) => expected(fromTokens(segs.filter((_, i) => i !== out && !skip.has(i)).flat())[a]);
      const full = score(-1);
      return segs.map((_, i) => (skip.has(i) ? 0 : full - score(i)));
    }
    /* Điểm chung của cả câu, từ 1 đến 5: trung bình các khía cạnh được nhắc tới. */
    function overall(text) {
      const all = predict(text).aspects, said = all.filter((a) => a.mentioned);
      return said.length ? said.reduce((s, a) => s + a.expected, 0) / said.length : all[1].expected;
    }
    return { predict, explain, overall, segment, tokenize };
  }

  /* Luật chủ đề lấy từ src/absa/topics.py. Trình duyệt cũ không hiểu lookbehind thì bỏ qua phần này. */
  function topicRules(raw) {
    try {
      const rules = Object.entries(raw).map(([k, t]) => [k, new RegExp(t.rule, "u")]);
      return (text) => { const s = tokenize(text).join(" "); return rules.filter(([, r]) => r.test(s)).map(([k]) => k); };
    } catch (_) { return () => []; }
  }

  root.ABSA = { load, tokenize, features, topicRules };
  if (typeof module !== "undefined" && module.exports) module.exports = root.ABSA;
})(globalThis);
