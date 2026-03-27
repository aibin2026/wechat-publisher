# wechat-publisher

> Markdown → 排版 → 微信公众号草稿箱，一行命令搞定。

## 功能

- Markdown → 微信内联 HTML 自动转换
- 10 套莫兰迪配色主题，支持随机切换
- 封面图自动合成（随机图 + Logo）
- 文首 GIF/图片插入
- 自定义字号、摘要、作者
- 自动上传素材到微信素材库
- 一键创建草稿
- 搭配 OpenClaw 可实现全自动化发布

## 快速开始

### 1. 安装依赖

```bash
pip install requests markdown
```

封面合成需要 ImageMagick：

```bash
# macOS
brew install imagemagick

# Ubuntu
sudo apt install imagemagick
```

### 2. 配置微信公众号

登录 [微信公众平台](https://mp.weixin.qq.com/) → 设置与开发 → 基本配置

- 获取 AppID 和 AppSecret
- 在「IP白名单」中添加你的服务器 IP

### 3. 设置环境变量

```bash
export WECHAT_APP_ID="你的AppID"
export WECHAT_APP_SECRET="你的AppSecret"
# 可选：Logo图片路径（用于自动合成封面）
export WECHAT_LOGO="/path/to/your/logo.png"
```

> 建议写入 `~/.bashrc` 或 `~/.zshrc`

### 4. 写文章

创建 Markdown 文件，顶部添加 frontmatter：

```yaml
---
title: 文章标题
author: 作者名
digest: 摘要文字（可选）
font-size: 17px
theme: rose
cover: /path/to/cover.png
header-gif: /path/to/header.gif
---

正文内容...
```

### 5. 发布到草稿箱

```bash
python3 wechat_publisher.py article.md
```

然后去公众号后台 → 草稿箱 → 预览 → 发布。

## 命令行参数

| 参数 | 说明 |
|------|------|
| `--no-cleanup` | 不清理旧草稿 |
| `--dry-run` | 只生成 HTML 预览，不调用 API |

## 10 套莫兰迪主题

在 frontmatter 的 `theme` 字段中选择，支持 `random` 随机切换。

| 主题名 | 风格 | 主色 |
|--------|------|------|
| rose 玫瑰暖阳 | 灰红 | #d4595e |
| ocean 海洋蓝 | 灰蓝 | #3a7bd5 |
| mint 薄荷清风 | 灰绿 | #3da87a |
| sunset 日暮余晖 | 灰橘 | #e08040 |
| purple 薰衣草田 | 灰紫 | #7c5cbf |
| ink 水墨丹青 | 灰色 | #333333 |
| sakura 樱花落雨 | 灰粉 | #d4567a |
| forest 深林雾霭 | 深绿 | #2e8b57 |
| gold 时光鎏金 | 暗金 | #c8960c |
| ocean-deep 远山黛蓝 | 深蓝 | #2a5f9e |

## 封面图

三种方式（优先级从高到低）：

1. **frontmatter 指定**：`cover: /path/to/image.png`
2. **环境变量 Logo 合成**：设置 `WECHAT_LOGO`，自动用随机背景图 + Logo 合成 900×383px 封面
3. **不设置**：封面留空（发布时可手动选择）

## 自定义主题

编辑脚本中的 `THEMES` 字典，添加你自己的配色：

```python
THEMES = {
    "mytheme": {
        "name": "我的主题",
        "primary": "#FF6B6B",
        "title_color": "#FF6B6B",
        "text": "#333333",
        "bg": "#ffffff",
        "h2_style": "border-left:4px solid #FF6B6B;padding-left:12px;",
    },
}
```

## 常见问题

| 问题 | 解决方案 |
|------|----------|
| 中文乱码 | 检查 Python 版本是否 ≥ 3.6 |
| 封面图报错 47001 | 脚本已自动使用 `type=thumb`，检查图片格式是否为 jpg/png |
| 正文超出 20480 字节 | 拆分成多篇或精简内容 |
| API 报错 -1 或 40001 | access_token 失效，脚本会自动重试；检查 AppID/Secret 和 IP 白名单 |

## License

MIT
