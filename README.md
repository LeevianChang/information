# AI 前沿日报

每天早上自动更新的中文 AI 日报 H5 页面,分「新闻动态 / 模型与产品 / 技术与研究」三个栏目,每条附原始来源。

## 目录

```
index.html                 页面(单文件,无需构建)
data/briefs/YYYY-MM-DD.json  每天一期
data/manifest.json         日期索引(由脚本生成,不要手改)
scripts/build_manifest.py  校验每期数据并重建索引
scripts/publish.sh         重建索引 + 提交 + 推送
```

## 本地预览

```bash
python3 -m http.server 8000
# 打开 http://localhost:8000
```

直接双击 index.html 打不开数据,因为浏览器禁止本地文件读取 JSON。

## 发布到 GitHub Pages

仓库 Settings → Pages → Source 选 “Deploy from a branch”,分支 `main`,目录 `/ (root)`。
之后访问 `https://<用户名>.github.io/information/`。

## 每期数据格式

```json
{
  "date": "2026-12-15",
  "summary": "今日要点,2–3 句",
  "highlights": ["要点一,一句话", "要点二", "..."],   // 页面上竖着逐条显示,3–6 条
  "sections": [
    {
      "id": "news",            // news | models | research
      "name": "新闻动态",
      "items": [
        {
          "title": "标题",
          "body": "1–2 句:发生了什么、为什么重要",
          "note": "可选:地区限制、时间窗口等提示",
          "sources": [{ "label": "来源名", "url": "https://..." }]
        }
      ]
    }
  ]
}
```

## 每日同步

1. 云端定时任务每天早上检索新闻,把当天的 `data/briefs/YYYY-MM-DD.json` 写进这个文件夹(需要 Mac 开机、Claude 桌面应用在运行)。
2. Mac 上的后台任务发现新文件后自动运行 `scripts/publish.sh`:校验数据、重建索引、提交并用你自己的 git 登录推送。

安装后台任务(只需一次,在 Mac 终端里):

```bash
cd ~/Documents/badcoin/information
bash scripts/install-autopush.sh
```

查看日志:`tail ~/Library/Logs/ai-daily-publish.log`。
如果日志里出现 `Operation not permitted`,是 macOS 拦住了后台程序读取「文稿」文件夹:到「系统设置 → 隐私与安全性 → 完全磁盘访问权限」里加入 `/bin/bash`,或把仓库移出「文稿」。

手动发布:`bash scripts/publish.sh`。
