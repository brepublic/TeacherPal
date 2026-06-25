# TeacherPal Prototype 使用和原理说明书

## 1. Prototype 概述

TeacherPal 是 Team Yellow Box 设计的面向教师的 AI 辅助教学诊断 prototype。它的核心目标不是简单地给学生打分，而是帮助教师更早发现隐藏的知识误区，减少重复批改工作，并把作业数据转化为可执行的课堂行动。

本 prototype 根据 `Answer.md` 中已有的产品描述实现，采用 Python 单文件 Web 应用形式，包含后端服务、演示数据、前端界面和学生作业预览生成逻辑。运行后，教师可以在浏览器中体验三个核心流程：

1. Assignment Studio：创建针对特定教材章节和学习目标的作业。
2. Marking Review：只复核 AI 标记出的异常或高风险答案。
3. Pre-class Briefing：在上课前快速查看误区聚类、重点学生和课堂干预建议。

该 prototype 适合用于比赛展示、用户访谈、概念验证和早期产品测试。

## 2. 文件结构

当前 prototype 主要由以下文件组成：

```text
prototype.py
README_prototype.md
prototype_manual_zh.md
Answer.md
```

各文件作用如下：

| 文件 | 作用 |
| --- | --- |
| `prototype.py` | 可运行的 Python Web prototype，包含后端、前端、API、演示数据和图片生成逻辑。 |
| `README_prototype.md` | 简短运行说明，适合快速启动。 |
| `prototype_manual_zh.md` | 本说明书，包含详细使用方式和实现原理。 |
| `Answer.md` | 原始产品构想和需求描述，是 prototype 的设计依据。 |

运行过程中可能会出现 `__pycache__` 文件夹，这是 Python 自动生成的缓存目录，不影响使用。

## 3. 运行环境

### 3.1 基本要求

建议使用：

```text
Python 3.10 或以上版本
```

本 prototype 尽量使用 Python 标准库实现，因此不需要安装 Flask、Django、Streamlit 等额外 Web 框架。

如果环境中安装了 Pillow，prototype 会生成更像真实手写提交的 PNG 预览图；如果没有 Pillow，也会自动回退到 SVG 图片预览，不影响主要演示流程。

### 3.2 在普通电脑上运行

在项目目录中执行：

```powershell
python prototype.py
```

启动成功后，终端会显示类似：

```text
TeacherPal Teacher Prototype running at http://127.0.0.1:8000
Press Ctrl+C to stop.
```

打开浏览器访问：

```text
http://127.0.0.1:8000
```

### 3.3 在当前 Codex 工作区运行

如果系统没有把 `python` 加入 PATH，可以使用当前工作区可用的 Python：

```powershell
& "C:\Users\colin\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" prototype.py
```

同样打开终端中显示的本地 URL。

### 3.4 指定端口运行

默认端口是 `8000`。如果该端口被占用，可以指定其他端口：

```powershell
python prototype.py --port 8010
```

程序也会自动尝试从指定端口开始寻找可用端口。例如指定 `8000` 时，如果 `8000` 被占用，会尝试 `8001`、`8002`，最多向后尝试 20 个端口。

### 3.5 停止服务

在运行服务的终端中按：

```text
Ctrl+C
```

即可停止 prototype。

## 4. 推荐演示流程

建议按照产品故事来演示，而不是只逐个点击页面。推荐讲法如下：

1. 教师先根据教材章节和学习目标创建一次短作业。
2. 学生提交后，系统不是要求教师检查所有答案，而是只显示 AI 认为需要复核的异常案例。
3. 教师确认或修正 AI 判断后，系统自动生成课前 briefing，让教师在一分钟内知道下一节课要重点处理什么。

这个流程对应真实教师的三个问题：

| 教师问题 | Prototype 对应功能 |
| --- | --- |
| 我应该出什么题才能发现学生是否真的理解？ | Assignment Studio |
| 我不可能逐题逐人仔细看，哪些地方最值得我检查？ | Marking Review |
| 明天上课前，我应该优先处理哪些误区和学生？ | Pre-class Briefing |

## 5. 页面一：Assignment Studio 使用说明

### 5.1 页面作用

Assignment Studio 用来模拟教师创建作业的过程。它展示 AI 如何根据教材、章节、学习目标和教师自然语言指令，生成一份用于发现隐藏误区的短作业。

它不是为了展示完整题库系统，而是为了验证一个核心假设：

```text
AI 能否帮助教师更快设计出“能暴露学生思维过程”的作业？
```

### 5.2 可操作内容

页面左侧是输入区域，包含：

| 字段 | 含义 |
| --- | --- |
| Textbook | 教材名称。 |
| Chapter | 当前教学章节。 |
| Learning objective | 想要检测的学习目标。 |
| Question type | 题型，如 mixed short answer、exit ticket 等。 |
| Teacher instruction | 教师补充指令，可以用自然语言描述想要检测什么。 |

点击 `Generate` 后，系统会重新生成右侧的作业问题。

点击 `Reset Demo` 后，系统会恢复初始演示数据。

### 5.3 演示重点

演示时可以强调：

1. 教师仍然掌握教学目标和出题方向。
2. AI 不是替代教师，而是把教师的意图转化为可执行的诊断题。
3. 生成的问题强调 reasoning evidence，即学生为什么这样做，而不是只看最终答案。

### 5.4 当前实现方式

当前 prototype 中，题目生成是规则模拟，不是真实调用大模型。系统会根据输入的 `chapter` 和 `objective` 重新组合四类题目：

1. Warm-up：检查前置知识。
2. Core check：直接检测目标概念。
3. Near-miss item：制造容易犯错的对比情境。
4. Exit check：让学生解释可能出现的错误。

这样做的原因是 prototype 阶段的重点是验证用户流程和产品价值，而不是先投入成本搭建完整 AI 题目生成系统。

## 6. 页面二：Marking Review 使用说明

### 6.1 页面作用

Marking Review 是 prototype 的核心页面。它模拟教师批改学生提交作业时的“例外式复核”流程。

传统批改方式中，教师需要逐个学生、逐题查看。TeacherPal 的设计是：

```text
系统先分析所有提交，只把不确定、重复出错或高风险误区显示给教师复核。
```

教师可以在这里接受、保留或拒绝 AI 判断。

### 6.2 页面结构

页面分为三列：

| 区域 | 作用 |
| --- | --- |
| Students | 学生列表，显示风险等级、趋势和预计复核时间。 |
| Submission preview | 学生作业预览，模拟手写/扫描作业。 |
| Teacher decision | AI 标记的问题、证据、解释和建议行动。 |

### 6.3 过滤器说明

页面顶部有三个过滤选项：

| 过滤器 | 作用 |
| --- | --- |
| Needs review | 只显示还需要教师复核的 AI 标记。 |
| All flags | 显示所有 AI 标记，包括已接受、已拒绝和待复核。 |
| Accepted | 只显示教师已经接受的 AI 判断。 |

### 6.4 学生风险等级

学生列表中的风险等级包括：

| 等级 | 含义 |
| --- | --- |
| High | 当前存在较严重或重复出现的误区，建议优先关注。 |
| Watch | 有一定风险，但可能只需要轻量检查。 |
| Low | 风险较低，通常不需要额外干预。 |

风险等级由当前 active flags 的严重程度累加得到。被教师拒绝的 flag 不再计入风险。

### 6.5 AI 标记内容说明

每个 AI 标记包含：

| 字段 | 含义 |
| --- | --- |
| Issue | 系统识别到的问题或误区。 |
| Concept | 对应知识点。 |
| Severity | 严重程度，数值越高越值得优先处理。 |
| Confidence | 系统对判断的确定程度。 |
| Evidence | 来自学生答案的证据。 |
| Why | 为什么这个答案可能代表某种误区。 |
| Suggested action | 建议教师采取的低干扰课堂行动。 |

这些字段体现了产品对教师信任感的设计：AI 不只给一个分数，而是给出可以验证的证据和解释。

### 6.6 教师操作

每个 AI 标记下方有四个操作：

| 按钮 | 作用 |
| --- | --- |
| Accept | 接受 AI 判断，该 flag 会进入已确认状态。 |
| Keep open | 保持待复核状态。 |
| Edit note | 添加教师备注，并接受该判断。 |
| Reject | 拒绝 AI 判断，该 flag 不再计入 active flags 和 briefing。 |

### 6.7 演示重点

演示时可以强调：

1. 教师不需要检查每一个答案，只需要复核 AI 认为重要的例外情况。
2. 每个判断都有 evidence 和 why，避免黑箱感。
3. 教师可以 reject 或 edit，系统保留教师控制权。
4. 教师操作会立即影响后续 briefing，形成闭环。

## 7. 页面三：Pre-class Briefing 使用说明

### 7.1 页面作用

Pre-class Briefing 模拟教师上课前在手机上查看的一分钟简报。它把已经确认或仍然 active 的误区整理成课堂行动建议。

这个页面回答四个问题：

```text
谁需要关注？
他们不理解什么？
系统为什么这样判断？
下一节课应该采取什么低干扰行动？
```

### 7.2 页面结构

该页面分为两个区域：

| 区域 | 作用 |
| --- | --- |
| 手机预览 | 展示教师上课前快速查看的 briefing。 |
| 右侧面板 | 展示课堂行动列表和 at-risk 学生排序。 |

### 7.3 手机 briefing 内容

手机视图中主要展示 misconception clusters，即误区聚类。

例如多个学生都把：

```text
2/3 + 1/4
```

错误算成：

```text
3/7
```

系统会把这些学生归为同一个 `Fraction addition` 误区，而不是让教师逐个处理。

### 7.4 Classroom actions

Classroom actions 区域给出建议教学动作，例如：

1. 先用一个全班例子讲解最大误区。
2. 让被标记的小组做 3 分钟同伴解释。
3. 课后只检查不确定案例，而不是重看所有作业。

这些建议体现产品的 low-disruption 原则：不是给教师增加大量额外补课任务，而是尽量嵌入正常课堂流程。

### 7.5 At-risk ranking

At-risk ranking 显示当前最需要关注的学生。排序依据包括：

1. 当前 flag 的严重程度。
2. 是否重复出现类似误区。
3. 是否仍处于 active 状态。

被教师 reject 的 flag 不会继续影响排序。

### 7.6 可操作功能

| 按钮 | 作用 |
| --- | --- |
| Start 60 sec read | 模拟教师在课前用 60 秒阅读 briefing。 |
| Copy summary | 复制当前 briefing 文本，便于粘贴到文档或展示材料。 |

## 8. 数据和状态说明

### 8.1 演示数据来源

prototype 内置了 6 名学生的模拟提交数据。每名学生包含：

1. 学生姓名和班级。
2. 提交时间。
3. 最近学习趋势。
4. 四道题的答案。
5. 一个或多个 AI 标记。

这些数据写在 `prototype.py` 的 `DEFAULT_STATE` 中。

### 8.2 状态存储方式

当前所有状态都存储在内存变量 `STATE` 中。

这意味着：

1. 页面刷新不会丢失当前状态。
2. 服务重启后会恢复初始数据。
3. 点击 `Reset Demo` 会主动恢复初始数据。
4. 当前版本没有连接数据库，也不会写入学生数据文件。

这种设计适合 prototype，因为演示稳定、部署简单、不会产生隐私风险。

### 8.3 Flag 状态

每个 AI 标记有三种状态：

| 状态 | 含义 |
| --- | --- |
| `needs_review` | 需要教师复核。 |
| `accepted` | 教师接受了 AI 判断。 |
| `rejected` | 教师拒绝了 AI 判断。 |

状态会影响：

1. 学生风险等级。
2. briefing 中的误区聚类。
3. at-risk 学生排序。
4. 侧边栏统计数字。

## 9. 后端实现原理

### 9.1 技术选择

后端使用 Python 标准库：

```python
http.server.ThreadingHTTPServer
http.server.BaseHTTPRequestHandler
```

没有使用 Flask 或 Django，主要原因是：

1. 减少安装依赖，方便比赛演示。
2. 单文件即可运行，便于检查和提交。
3. prototype 阶段业务逻辑较轻，不需要完整 Web 框架。

### 9.2 服务启动流程

程序入口是：

```python
if __name__ == "__main__":
    main()
```

`main()` 会完成以下工作：

1. 读取命令行参数 `--host` 和 `--port`。
2. 调用 `recalculate_state(STATE)` 初始化统计数据。
3. 调用 `build_server()` 创建 HTTP 服务。
4. 打印本地访问 URL。
5. 通过 `serve_forever()` 持续处理请求。

### 9.3 路由设计

prototype 实现了以下主要路由：

| 路由 | 方法 | 作用 |
| --- | --- | --- |
| `/` | GET | 返回完整前端 HTML 页面。 |
| `/index.html` | GET | 返回完整前端 HTML 页面。 |
| `/api/state` | GET | 返回当前完整应用状态。 |
| `/api/generate_assignment` | POST | 根据教师输入模拟生成作业。 |
| `/api/review` | POST | 更新某个 AI flag 的教师决策。 |
| `/api/reset` | POST | 重置演示数据。 |
| `/assets/submission/{student_id}.png` | GET | 生成并返回学生作业预览图。 |

### 9.4 状态重算逻辑

核心函数是：

```python
recalculate_state(state)
```

它会根据当前学生和 flag 状态重新计算：

1. 每个学生的 active flag 数量。
2. 每个学生的风险分数。
3. 每个学生的风险等级。
4. 全班误区聚类。
5. at-risk 学生排序。
6. briefing 统计数据。

这使得教师在 Marking Review 中的每次操作都会实时反映到 Pre-class Briefing。

### 9.5 作业生成逻辑

核心函数是：

```python
update_assignment(payload)
```

它读取前端提交的：

1. `textbook`
2. `chapter`
3. `objective`
4. `question_type`
5. `teacher_prompt`

然后生成四个模拟问题。当前版本是规则生成，不调用真实 AI API。

如果未来接入大模型，可以把这个函数替换为：

1. 根据教材章节检索知识点。
2. 把教师指令和学习目标发送给模型。
3. 要求模型输出结构化 JSON。
4. 前端继续使用同样的数据结构渲染问题。

### 9.6 教师复核逻辑

核心函数是：

```python
update_review(payload)
```

前端发送：

```json
{
  "student_id": "s1",
  "flag_id": "f1",
  "decision": "accepted"
}
```

后端找到对应学生和 flag，更新状态，然后调用 `recalculate_state()` 重新生成全局统计和 briefing。

如果教师通过 `Edit note` 添加备注，payload 中还会包含 `note` 字段。

### 9.7 学生作业预览生成

核心函数是：

```python
submission_asset(student_id)
```

它会根据学生答案动态生成一张作业预览图。生成逻辑如下：

1. 优先使用 Pillow 生成 PNG。
2. 绘制纸张背景、横线、边框和学生答案。
3. 对被 AI 标记的问题画出红色框线。
4. 如果 Pillow 不可用，则返回 SVG 版本。

这个设计让 prototype 更像真实产品，而不是只有表格和文字。

## 10. 前端实现原理

### 10.1 单页应用结构

前端 HTML、CSS 和 JavaScript 都写在 `prototype.py` 的 `HTML` 字符串中。浏览器打开 `/` 时，后端直接返回这一整段页面。

前端是一个轻量单页应用，主要通过 JavaScript 控制三个 view：

1. `assignmentView`
2. `reviewView`
3. `briefingView`

点击左侧导航时，页面不会重新加载，只会切换当前显示的 view。

### 10.2 数据加载

页面启动时调用：

```javascript
loadState()
```

它会请求：

```text
GET /api/state
```

拿到后端状态后，调用：

```javascript
renderAll()
```

重新渲染所有页面区域。

### 10.3 前端渲染函数

主要渲染函数包括：

| 函数 | 作用 |
| --- | --- |
| `renderShell()` | 渲染侧边栏统计和更新时间。 |
| `renderAssignment()` | 渲染作业生成页面。 |
| `renderReview()` | 渲染学生列表、作业预览和 AI flag。 |
| `renderBriefing()` | 渲染手机 briefing、课堂行动和学生排序。 |

### 10.4 交互请求

前端通过 `fetch()` 与后端通信：

| 前端动作 | 请求 |
| --- | --- |
| 生成作业 | `POST /api/generate_assignment` |
| 接受、拒绝或保留 flag | `POST /api/review` |
| 重置演示 | `POST /api/reset` |
| 加载学生作业图片 | `GET /assets/submission/{id}.png` |

每次操作成功后，前端都会用后端返回的新状态重新渲染页面。

## 11. 当前 prototype 与真实产品的区别

当前版本是可演示的 prototype，不是完整生产系统。主要差异如下：

| 能力 | 当前 prototype | 真实产品可能实现 |
| --- | --- | --- |
| 作业生成 | 规则模拟 | 调用大模型和题库生成。 |
| 手写识别 | 使用内置文本和模拟图片 | OCR 识别真实学生手写作业。 |
| AI 分析 | 内置 flag 数据 | 根据标准答案、教材内容和推理过程自动分析。 |
| 数据存储 | 内存状态 | 数据库和用户账号系统。 |
| 权限管理 | 无登录 | 学校、教师、班级、学生权限控制。 |
| 隐私安全 | 本地演示数据 | 加密、审计、数据脱敏和合规管理。 |
| 教材接入 | 手动输入章节 | 教材知识图谱和课程标准映射。 |

## 12. 如何向评委解释这个 prototype

可以用下面这段话介绍：

```text
这个 prototype 展示的是 TeacherPal 的核心闭环：教师先用 AI 辅助生成针对学习目标的诊断作业；学生提交后，系统不要求教师逐题逐人检查，而是只把可能代表隐藏误区的答案标记出来；教师可以接受、拒绝或备注 AI 判断；最后系统把这些判断聚类成课前一分钟 briefing，告诉教师下一节课最应该处理什么误区、哪些学生需要关注，以及可以采取什么低干扰课堂行动。
```

可以进一步强调：

1. 它不是一个普通批改工具，而是一个 misconception detection workflow。
2. 它不是用 AI 替代教师，而是减少教师的信息筛选负担。
3. 它把单个学生的错误转化为 group-first classroom action。
4. 它通过 evidence、why 和 teacher decision 保持可验证性和教师控制权。

## 13. 演示话术建议

### 13.1 开场

```text
教师最大的问题不是不知道学生分数低，而是不知道学生为什么错，以及哪些隐藏误区正在积累。TeacherPal 的目标是帮助教师在不增加额外工作量的情况下，更早发现这些误区。
```

### 13.2 Assignment Studio

```text
教师只需要输入教材章节和学习目标，系统会生成更适合发现思维过程的短作业。重点不是多出题，而是出能暴露 misconception 的题。
```

### 13.3 Marking Review

```text
这里采用 exception-only review。教师不需要看所有作业，只需要复核 AI 标记出的高价值案例。每个标记都有证据、解释和建议行动，因此不是黑箱分数。
```

### 13.4 Pre-class Briefing

```text
上课前，教师可以在一分钟内看到最重要的误区聚类、重点学生和课堂处理建议。系统优先推荐全班或小组层面的低干扰行动，而不是让教师额外补习每一个学生。
```

## 14. 可扩展方向

后续如果继续开发，可以按以下顺序扩展：

1. 接入真实 OCR，用于识别学生手写作业。
2. 接入大模型，根据标准答案和学生推理过程生成 AI flag。
3. 增加教师上传教材章节或题目参考答案的功能。
4. 增加班级和学生历史记录，追踪长期弱点。
5. 增加导出 briefing 为 PDF 或消息通知的功能。
6. 增加教师反馈学习，让 AI flag 更贴合具体教师的判断习惯。
7. 增加学校级数据看板，但保持教师端低认知负担。

## 15. 常见问题

### 15.1 为什么不用 Streamlit 或 Flask？

为了让 prototype 更容易运行和提交，当前版本只使用 Python 标准库。这样评委或队友只要有 Python，就能直接启动。

### 15.2 为什么没有真实 AI API？

prototype 阶段的目标是验证产品流程和用户价值。真实 AI 可以后续接入，但早期演示更重要的是说明：

1. 教师如何创建任务。
2. 教师如何复核 AI 判断。
3. 系统如何把判断转化为课堂行动。

### 15.3 数据会保存吗？

不会持久保存。所有数据都在内存中，重启服务后恢复初始状态。

### 15.4 可以离线演示吗？

可以。prototype 不需要访问互联网。

### 15.5 为什么 briefing 会随着教师操作变化？

因为每次教师接受、拒绝或保留 AI flag 后，后端都会重新计算 active flags、误区聚类和学生风险排序。

## 16. 快速检查清单

演示前可以检查：

1. Python 能正常运行。
2. `prototype.py` 能启动并打印本地 URL。
3. 浏览器能打开 `http://127.0.0.1:8000`。
4. Assignment Studio 中点击 `Generate` 后题目会更新。
5. Marking Review 中点击 `Accept` 或 `Reject` 后统计数字会变化。
6. Pre-class Briefing 中误区聚类和学生排序会跟随教师决策变化。
7. 需要重新演示时点击 `Reset Demo`。

## 17. 一句话总结

TeacherPal prototype 展示了一个低负担、可验证、教师可控的 AI 教学诊断流程：从诊断作业生成，到例外式批改复核，再到课前行动 briefing，帮助教师更早发现隐藏误区并采取低干扰干预。
