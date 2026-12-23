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

  function load(raw) {
    const vocab = new Map(raw.vocab.split("\n").map((v, i) => [v, i]));
    const V = vocab.size, K = 6, idf = new Uint16Array(bytes(raw.idf).buffer);
    const W = new Int8Array(bytes(raw.weights).buffer);

    function fromTokens(toks) {
      const tf = new Map();
      for (const f of features(toks)) {
        const i = vocab.get(f);
        if (i !== undefined) tf.set(i, (tf.get(i) || 0) + 1);
      }
      let norm = 0;
      const x = [];
      for (const [i, c] of tf) {
        const v = (1 + Math.log(c)) * idf[i] * raw.idfScale;
        x.push([i, v]);
        norm += v * v;
      }
      norm = Math.sqrt(norm) || 1;
      return raw.aspects.map((_, a) => {
        const z = raw.bias[a].slice();
        for (let k = 0; k < K; k++) {
          const base = (a * K + k) * V;
          let sum = 0;
          for (const [i, v] of x) sum += W[base + i] * v;
          z[k] += (sum * raw.scale[a]) / norm;
        }
        const m = Math.max(...z), e = z.map((q) => Math.exp(q - m)), s = e.reduce((p, q) => p + q, 0);
        return e.map((q) => q / s);
      });
    }

    /* Điểm kỳ vọng khi khía cạnh được nhắc tới. */
    const expected = (p) => p.slice(1).reduce((s, q, i) => s + q * (i + 1), 0) / (1 - p[0] || 1);

    function predict(text) {
      const toks = tokenize(text);
      const proba = fromTokens(toks);
      return {
        known: toks.length > 0,
        aspects: raw.aspects.map((name, a) => {
          const p = proba[a], best = p.indexOf(Math.max(...p)), five = p.slice(1);
          return {
            name, proba: p, mentioned: toks.length > 0 && best > 0,
            score: five.indexOf(Math.max(...five)) + 1, expected: expected(p),
          };
        }),
      };
    }

    /* Ảnh hưởng của từng từ: điểm kỳ vọng thay đổi bao nhiêu khi bỏ từ đó khỏi câu. */
    function explain(text, a) {
      const segs = segment(text), full = expected(fromTokens(segs.flat())[a]);
      return segs.map((_, i) => full - expected(fromTokens(segs.filter((__, j) => j !== i).flat())[a]));
    }
    return { predict, explain, segment, tokenize };
  }

  root.ABSA = { load, tokenize, features };
  if (typeof module !== "undefined" && module.exports) module.exports = root.ABSA;
})(globalThis);
