# Unsplash 图片搜索脚本

使用 playwright-stealth 在 Unsplash 上搜索图片并获取原始 URL 的 Python 脚本。

## 功能

- 使用 `playwright-stealth` 绕过反爬虫检测
- 支持关键词搜索
- 可指定返回结果数量（默认 1）
- 输出高质量原始图片 URL

## 安装

### 方式一：全局安装（推荐）

```bash
# 从项目目录安装为全局工具
uv tool install .

# 安装 Playwright 浏览器
~/.local/bin/uvx --with playwright playwright install chromium

# 或使用已安装的工具
unsplash-search playwright install chromium
```

### 方式二：本地运行

```bash
# 安装依赖
uv sync

# 安装 Playwright 浏览器
uv run playwright install chromium
```

## 使用

### 全局安装后

```bash
# 搜索 1 张猫咪图片（默认）
unsplash-search cat

# 搜索 5 张狗狗图片
unsplash-search dog -n 5

# 查看帮助
unsplash-search --help
```

### 本地运行

```bash
# 搜索 1 张猫咪图片（默认）
uv run python main.py cat

# 搜索 5 张狗狗图片
uv run python main.py dog -n 5

# 查看帮助
uv run python main.py --help
```

### 卸载全局工具

```bash
uv tool uninstall playwright-stealth-demo
```

## 输出示例

```
https://plus.unsplash.com/premium_photo-1667030474693-6d0632f97029?q=80&w=2000&auto=format
https://images.unsplash.com/photo-1495360010541-f48722b34f7d?q=80&w=2000&auto=format
```

## 反爬虫绕过技术

### 遇到的问题

1. **API 变化**：`playwright-stealth` v2.0+ 版本 API 发生变化，旧文档中的 `stealth_async` 函数已不存在。

2. **Headless 模式检测**：Unsplash 会检测 headless 浏览器，导致：
   - 页面元素选择器找不到
   - 超时错误
   - 返回空内容

### 解决方案

| 技术 | 说明 |
|------|------|
| playwright-stealth | 应用多种反检测策略 |
| 禁用自动化特征 | `--disable-blink-features=AutomationControlled` |
| 真实 User-Agent | 模拟真实浏览器 |
| 真实视口大小 | 1920x1080 |
| 多重等待策略 | networkidle/domcontentloaded 兜底 |
| 额外等待时间 | 让懒加载图片完成加载 |

### 核心代码

```python
# 创建 Stealth 实例并应用到上下文
stealth = Stealth()
await stealth.apply_stealth_async(context)

# 启动浏览器时禁用自动化检测
browser = await p.chromium.launch(
    headless=True,
    args=['--disable-blink-features=AutomationControlled']
)

# 设置真实浏览器指纹
context = await browser.new_context(
    viewport={'width': 1920, 'height': 1080},
    user_agent='Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) ...'
)
```

## 依赖

- Python >= 3.14
- playwright >= 1.49.0
- playwright-stealth >= 2.0.1
