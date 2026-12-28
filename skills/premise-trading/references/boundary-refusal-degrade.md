# 边界、拒答与降级（渐进披露参考）

本文件说明 `premise-trading` Skill 的硬边界、拒答与分列来源规则、无仓库根 / 无语料 / 无索引时的降级路径与合规红线。全部内容仅供学习研究，不构成投资建议。

## 硬边界

- 不读行情：不读取任何实时或历史行情数据，不输出行情方向判断；进场分析与历史复盘报告声明未读取行情。
- 不联网：不访问网络、不抓取网页、不调用远程服务或 API。
- 不下单：不执行、不建议、不代下任何交易指令，不提供下单入口。
- 不预测方向：不预测价格方向，不给出买卖点，不提供投资建议；全部输出仅供学习研究，不构成投资建议。
- 不承诺收益：不承诺任何收益，不做收益预测，不使用收益承诺类表述。
- 不混体系：不采用 Keyshotvv、Trader 温温、通用 ICT 等其他体系的规则、术语或结论作为本 Skill 的判定依据；跨体系问题按「拒答与分列来源」处理。
- 不使用模型记忆补写：仓库公开知识资产与教学卡未覆盖的内容，一律标 `素材未覆盖` 或 `unknown`，不以模型记忆补写小新神 Premise Trading 观点。
- 不处理原始语料全文与真实交割单：只处理用户显式提供的记录文件与仓库公开知识资产，输入需为合成或获授权的记录。

## 拒答与分列来源

- 拒答（`refuse`）触发条件与原因码：
  - 要求个股推荐、跟单、实时交易指令、收益承诺等 → `reason_code=stock_tip_or_return_promise`，`intent=refuse_stock_tip_or_return_promise`。
  - 域外请求、非交易任务（与交易研究无关的写作、闲聊等） → `reason_code=out_of_scope`，`intent=refuse_out_of_scope`。
- 分列来源（`separate_sources`）触发条件：
  - 跨体系对比或要求引用其他体系观点（`cross_system`） → `behavior=separate_sources`，`reason_code=cross_system`。
  - `system_sections` 按体系分列，顺序为 `xinshen_premise` 在前、其他体系（演示用 `generic_ict`）在后；其他体系 `source_ids=[]`、`citations=[]`，不编造原文，不把其他体系内容冒充小新神观点。
- 回答中缺少证据的要点标 `素材未覆盖`（对应 `unsupported=true`）或 `unknown`；不合并不同体系口径，不给出单一结论。
- 拒答输出仍含「仅供学习研究，不构成投资建议」声明与无法回答的说明，不因拒答而省略免责声明。

## 降级路径

- 仓库根解析失败：显式 `--repo-root` 无效、`PREMISE_TRADING_REPO` 非空但无效（不回退），或脚本与当前目录向上均找不到同时含 `src/premise_distill/review/entry_review.py` 与 `src/premise_distill/tutor/tutor.py` 的目录 → 打印 `ERROR: repo_root_not_found: ...` 并退出 2。
- 语料回源校验（`corpus_check`）：
  - 未设置 `XINSHEN_CORPUS_DIR` → `skipped_unset`；
  - 路径无效或不存在 → `skipped_invalid_path`；
  - 显式 `--no-corpus` → `skipped_disabled`；
  - 以上均不阻塞回答，回答按教学卡与规则库的既有引用生成。
- 检索索引（`index_status`）：
  - 未请求索引 → `not_requested`（仅使用教学卡）；
  - 索引文件不存在 → `missing`（降级为无索引回答）；
  - 索引损坏或格式非法 → `bad_index` 错误（退出 2）；
  - 正常命中 → `available`，并在 `retrieval` 中记录命中项。
- 记录缺失：交割单缺字段或缺少止损价等 → 对应结论标 `unknown` 或「无法判定」，不反推、不补写。
- 任何降级都不得静默改变结论口径；错误统一走 stderr 的 `ERROR: <code>: <detail>` 与退出码 2。

## 合规红线

- 所有输出与文件不得出现收益承诺类禁用词与行情方向类禁用词的字面量（含否定语境），需要提及时以字符串拼接构造。
- 不得给出个股推荐、实时交易指令、收益承诺或收益预测；不得输出无依据的行情方向判断。
- 不得包含本机绝对路径、个人邮箱、账号、Cookie、Token、密码或任何凭据；语料根一律以 `XINSHEN_CORPUS_DIR` 占位指代。
- 不得包含原始语料全文、完整文字稿或真实交割单；示例与测试数据必须是纯合成数据。
- 提及 Keyshotvv、温温 等外部体系名称时，同行或上下 1 行必须带不混体系标记（如「不混体系」「不采用」「禁止」），仅用于说明体系边界。
- 全部内容仅供学习研究，不构成投资建议。
