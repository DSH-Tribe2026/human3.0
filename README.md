# 创空间 Human3.0

> AI 人生战略访谈与阶段性规划工具。  
> 项目类型：AI 对话 → 结果生成（阶段规划建议 → 用户二次修正 → 导出 MD/PDF）。  
> 归属：渝乐盟 / 创空间（魔搭社区项目）  
> 新成员：**Dke（蛋壳）**，负责 Human3.0 的访谈与规划输出。

## 在线体验

- ModelScope 创空间：<https://www.modelscope.cn/studios/Milaifon/human3.0>

## 仓库

- GitHub（公开）：<https://github.com/DSH-Tribe2026/human3.0>
- CNB：<https://cnb.cool/yuleague/Dtribe/human3.0>

## 项目定位

Human3.0 基于 Dan Koe 的 Human 3.0 框架，把人生发展拆成四个象限：

- 心智 Mind
- 身体 Body
- 精神 Spirit
- 事业 Vocation

通过 AI 多轮一对一访谈，识别用户当前阶段、核心问题与最大杠杆点，输出一份可执行、可二次修正的阶段规划。

## 当前 MVP

- Dke（蛋壳）多轮访谈；
- 四象限/核心问题/最大杠杆点/90 天计划提示词；
- 支持用户继续对话做第二轮修正；
- 支持导出当前方案为 Markdown / PDF；
- 基于 ModelScope 推理 API（默认 `Qwen/Qwen3.8-Flash-Next`）；
- 运行密钥通过创空间 Secrets 注入，不写入代码。

## 项目文档

- [项目立项说明](docs/project-brief.md)
- [Dke（蛋壳）提示词](docs/dke-prompt.md)
- [Dke（蛋壳）身份说明](docs/dke-identity.md)
- [路线图](docs/roadmap.md)

## 部署

- 通过 `app.py` 部署到 ModelScope 创空间（Gradio，端口 7860）；
- 模型密钥环境变量：`MODELSCOPE_API_KEY`；
- 可选环境变量：`HUMAN30_MODEL`（默认 `Qwen/Qwen3.8-Flash-Next`）。

## License

MITNC-1.1，见 [LICENSE](LICENSE)。
