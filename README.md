# 微信公众号一键发布工具

将 Markdown 文章自动排版为微信公众号格式，上传素材并创建草稿。一行命令搞定。

## 功能

- 📝 Markdown → 微信内联 HTML（完美兼容公众号编辑器）
- 🎨 10 套莫兰迪色系主题，随机或指定
- 📸 自动生成封面（随机背景 + Logo 合成）
- 🖼️ 自动上传正文图片和文首动图
- ✂️ 自动截取摘要
- 🧹 自动清理旧草稿

## 主题预览

| 主题 | 色调 | 适用场景 |
|------|------|----------|
| xinling | 莫兰迪红 | 情感/心理 |
| binjieai | 莫兰迪蓝 | 科技/AI |
| mint | 薄荷绿 | 清新/生活 |
| sunset | 暖橘色 | 温暖/治愈 |
| purple | 薰衣草紫 | 文艺/优雅 |
| ink | 水墨灰 | 中式/严肃 |
| sakura | 樱花粉 | 浪漫/温柔 |
| forest | 森林绿 | 沉稳/内敛 |
| gold | 鎏金色 | 高级/质感 |
| ocean | 黛蓝色 | 深邃/沉静 |

## 安装

```bash
pip install markdown requests
# 封面生成需要 ImageMagick
brew install imagemagick  # macOS
apt install imagemagick   # Ubuntu
```

## 使用方法

### 1. 设置环境变量

```bash
export WECHAT_APP_ID="你的AppID"
export WECHAT_APP_SECRET="你的AppSecret"
export WECHAT_LOGO="/path/to/logo.png"        # 可选，用于自动生成封面
export WECHAT_HEADER_GIF="/path/to/header.gif" # 可选，文首动图
```

### 2. 准备 Markdown 文件

在文件开头添加 frontmatter：

```markdown
---
title: 文章标题
theme: xinling
digest: 50字以内的转发文案
author: 作者名
cover: /path/to/cover.png
header-gif: /path/to/header.gif
font-size: 17
---

正文内容...
```

**必填字段**：`title`、`theme`、`digest`

**可选字段**：`author`、`cover`、`header-gif`、`font-size`（默认17）

### 3. 执行发布

```bash
# 预览（不调用API）
python3 wechat_publisher.py article.md --dry-run

# 正式发布（创建草稿到公众号后台）
python3 wechat_publisher.py article.md

# 不清理旧草稿
python3 wechat_publisher.py article.md --no-cleanup
```

## 排版特性

- 所有样式使用内联 CSS，兼容公众号编辑器
- 标题居中/主题色，正文 17px 1.8 倍行高
- 引用块左边框 + 背景色
- 代码块圆角 + 等宽字体
- 图片居中 + 圆角
- 自动将远程图片下载并上传到微信素材库

## 注意事项

- 正文大小限制 20KB（微信 API 限制）
- 封面图建议 900×383px（2.35:1）
- 标题建议不超过 64 字符
- 摘要不超过 120 字（约 200 字节）

## License

MIT
