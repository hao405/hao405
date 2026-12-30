<p align="center"><a href="https://github.com/hao405">English</a> &nbsp;·&nbsp; <strong>简体中文</strong></p>

<p align="center"><img width="100%" src="./assets/terminal.svg" alt="hao405 · Agent Skills 开源爱好者"></p>

<p align="center"><strong>我喜欢把反复叮嘱 AI 的那几句话，写成开源的 Agent Skills。</strong></p>

### [`cagy`](https://github.com/hao405/agy-codex-loop) · `Antigravity × Codex`

> “只改说好的文件。改完跑测试，再找个没参与写代码的 Agent 看一遍。”

我把这几步写进了 **cagy**。遇到复杂的改动，Antigravity 先做计划，Codex 动手改。测试和文件检查都通过后，再开一个只读的 Codex 会话审查代码。

如果 Agent 顺手改了别的文件呢？我在[这个测试](https://github.com/hao405/agy-codex-loop/blob/3a9914df203c4f92319deada8fb127e0c866ccc5/tests/test_loop_state.py#L141-L161)里故意改了不该碰的配置文件 `secret.env`。脚本必须把它揪出来，报出文件名，测试才算通过。

**[试试 cagy ↗](https://github.com/hao405/agy-codex-loop/blob/main/README_CN.md#L81-L121)** &nbsp;·&nbsp; [SKILL.md](https://github.com/hao405/agy-codex-loop/blob/main/SKILL.md) &nbsp;·&nbsp; [提建议](https://github.com/hao405/agy-codex-loop/issues)

### 过去一年的 GitHub 动态

<p align="center"><img width="100%" src="./assets/activity.svg" alt="过去一年的贡献总数、活跃天数、单日最高贡献数，以及在贡献日历上移动的像素贪吃蛇"></p>
