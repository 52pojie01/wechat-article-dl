# wechat-article-dl

微信公众号文章批量下载器，将文章抓取并导出为 Markdown 文件。

## 功能

- ✅ 输入公众号文章 URL 列表（从文件读取或命令行传入）
- ✅ 抓取文章标题、正文、发布时间
- ✅ 导出为格式化的 Markdown 文件
- ✅ 批量下载支持
- ✅ 进度条显示（基于 tqdm）

## 安装

```bash
pip install -r requirements.txt
```

## 使用方法

### 从命令行传入 URL

```bash
# 单篇
python wechat_dl.py "https://mp.weixin.qq.com/s/xxxxx"

# 多篇（逗号分隔）
python wechat_dl.py "https://mp.weixin.qq.com/s/aaa,https://mp.weixin.qq.com/s/bbb"
```

### 从文件读取 URL

```bash
# urls.txt 每行一个 URL
python wechat_dl.py -f urls.txt

# 等价写法
python wechat_dl.py -f urls.txt -o articles/
```

### 从 stdin 读取

```bash
cat urls.txt | python wechat_dl.py
```

### 指定输出目录

```bash
python wechat_dl.py -f urls.txt -o ./my_articles
```

### 关闭进度条

```bash
python wechat_dl.py -f urls.txt --no-progress
```

## URL 文件格式

每行一个 URL，`#` 开头的行为注释：

```text
# 科技类
https://mp.weixin.qq.com/s/xxxxxxxxxx
https://mp.weixin.qq.com/s/yyyyyyyyyy

# 生活类
https://mp.weixin.qq.com/s/zzzzzzzzzz
```

## 输出示例

每篇文章生成一个 `.md` 文件：

```markdown
# 文章标题

> 发布时间：2024年01月15日

> 原文链接：https://mp.weixin.qq.com/s/xxxxx

---

正文内容……
```

## 注意事项

- 部分文章可能需要微信登录才能查看，此类文章无法抓取正文
- 建议控制下载频率，避免触发反爬机制
- 仅供个人学习研究使用
