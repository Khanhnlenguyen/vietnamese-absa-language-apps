// Đọc danh sách câu từ stdin, in ra chủ đề do docs/model.js và docs/topics.js nhận được.
const path = require("path");
const docs = path.join(__dirname, "..", "docs");
const ABSA = require(path.join(docs, "model.js"));
require(path.join(docs, "topics.js"));
const find = ABSA.topicRules(globalThis.TOPICS);
const texts = JSON.parse(require("fs").readFileSync(0, "utf-8"));
process.stdout.write(JSON.stringify(texts.map(find)));
