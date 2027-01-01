# XGUNNER 全球品牌宣传站

这是 XGUNNER 2.4G 无线光枪的多语言品牌宣传站，用来让更多玩家、主播、零售商和媒体知道这款产品。购买、软件下载和售后仍以官网为准：

- 官网与商店：https://hwhxg.com/
- 配置软件：https://hwhxg.com/downloads/
- Discord：https://discord.gg/RsJaPSPBGp

## 本地预览

```bash
python -m http.server 8000 --bind 127.0.0.1
```

然后打开 `http://127.0.0.1:8000/public/`。

## 页面

- `/public/index.html` 品牌首页
- `/public/setup.html` 安装指南
- `/public/faq.html` 常见问题
- `/public/press.html` 媒体资料
- `/public/kit.html` 可复制的多语言传播文案

站点支持简体中文、English、日本語、한국어、Deutsch、Français、Español、Português。

## 对外口径

- 品牌拼写统一为 **XGUNNER**
- 这是游戏手柄，不是武器，不能发射任何物体
- 不含游戏，与游戏发行商无关
- 不要使用“全球最好 / 最受欢迎”这类无法核对的排名口号
- 价格、发货范围以官网实时页面为准

内部执行方案见 `campaign/playbook.md`。
