# 图片搜索脚本

使用 playwright-stealth 在 Unsplash 和 Google Images 上搜索图片并获取 URL 的 Python 脚本。

## 功能

- 使用 `playwright-stealth` 绕过反爬虫检测
- 支持 Unsplash 和 Google Images 两种图片来源
- 支持关键词搜索
- 可指定返回结果数量（默认 1）
- 输出图片 URL（Unsplash 为高质量原图，Google Images 为缩略图）

## 安装

### 方式一：全局安装（推荐）

```bash
# 从项目目录安装为全局工具
uv tool install .

# 安装 Playwright 浏览器
~/.local/bin/uvx --with playwright playwright install chromium

# 或使用已安装的工具
unsplash-search playwright install chromium
google-images playwright install chromium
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

**Unsplash 搜索（高质量原图）：**
```bash
# 搜索 1 张猫咪图片（默认）
unsplash-search cat

# 搜索 5 张狗狗图片
unsplash-search dog -n 5

# 查看帮助
unsplash-search --help
```

**Google Images 搜索（缩略图）：**
```bash
# 搜索 1 张猫咪图片（默认）
google-images cat

# 搜索 5 张狗狗图片
google-images dog -n 5

# 查看帮助
google-images --help
```

### 本地运行

**Unsplash 搜索：**
```bash
# 搜索 1 张猫咪图片（默认）
uv run python main.py cat

# 搜索 5 张狗狗图片
uv run python main.py dog -n 5
```

**Google Images 搜索：**
```bash
# 搜索 1 张猫咪图片（默认）
uv run python google_images.py cat

# 搜索 5 张狗狗图片
uv run python google_images.py dog -n 5
```

### 卸载全局工具

```bash
uv tool uninstall playwright-stealth-demo
```

## 输出示例

**Unsplash（高质量原图）：**
```
https://plus.unsplash.com/premium_photo-1667030474693-6d0632f97029?q=80&w=2000&auto=format
https://images.unsplash.com/photo-1495360010541-f48722b34f7d?q=80&w=2000&auto=format
```

**Google Images（缩略图）：**
```
https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQeU6CzgOvFAvrMXn2YX5EqFOTsq84LIMD5llVWEm3t8Xo4419LnrcesDBc&s
https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRO1jPsVSz9AQVIYK99hxeoVpcfV6jRZoJPqrkyEQxvvDU2HaqgH0Ppw3JE&s
```

## 反爬虫绕过技术

### 遇到的问题

1. **API 变化**：`playwright-stealth` v2.0+ 版本 API 发生变化，旧文档中的 `stealth_async` 函数已不存在。

2. **Headless 模式检测**：Unsplash 和 Google 都会检测 headless 浏览器，导致：
   - 页面元素选择器找不到
   - 超时错误
   - 返回空内容

3. **Google Images 复杂结构**：
   - 使用缩略图 URL，原图需要点击预览面板
   - 预览面板通过 JavaScript 动态加载
   - 网络请求拦截方式复杂且不稳定

### 解决方案

| 技术 | 说明 |
|------|------|
| playwright-stealth | 应用多种反检测策略 |
| 禁用自动化特征 | `--disable-blink-features=AutomationControlled` |
| 真实 User-Agent | 模拟真实浏览器 |
| 真实视口大小 | 1920x1080 |
| 多重等待策略 | networkidle/domcontentloaded 兜底 |
| 额外等待时间 | 让懒加载图片完成加载 |
| Google 缩略图方案 | 直接返回缩略图 URL，避免复杂交互 |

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

## 项目结构

```
.
├── main.py           # Unsplash 图片搜索脚本
├── google_images.py  # Google Images 图片搜索脚本
├── pyproject.toml    # 项目配置
└── README.md         # 项目文档
```
