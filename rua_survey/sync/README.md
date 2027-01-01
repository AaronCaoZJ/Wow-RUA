# 综述镜像的同步方法

`../RUA_Survey.md` 是线上 Claude Doc「RUA 综述」的 Markdown 镜像。改动先在线上做,再按下面的步骤重新导出,导出结果直接提交到 `main`。不要只改镜像。

## 步骤

1. 用 Claude Docs 连接器读主文档全文:`ref = {"object":"node","id":"80435383-8bfb"}`,`container = {"kind":"project","id":"388JdcnTBhg53fHWANnSac"}`,`payload = {"kind":"view"}`。
2. 结果会分页。按回复里的 `next` 原样续读,直到 `complete: true`。`next` 可能带 `parentId`(页断在表格或列表中间),也照原样传。
3. 每一页都要留下来:超长的结果会自动落盘成 JSON 文件,直接用;直接显示在对话里的页,把其中的 `xml` 原样存成一个 `.xml` 文件。
4. 运行:

   ```bash
   python3 -I rua_survey/sync/doc2md.py --embeds rua_survey/sync/embeds.json --date 2027-01-01 -o rua_survey/RUA_Survey.md page1.json page2.xml page3.json
   ```

   页按读取顺序给。脚本按块 id 把截断处接起来;页来自不同 rev、或有截断处找不到时会报错退出。
5. 检查:
   - 脚本打印的标题数和线上一致;
   - `git diff rua_survey/RUA_Survey.md` 只有预期的改动;
   - 末尾一行是「本次同步:日期,线上 rev N」。
6. 提交并推到 `main`,提交信息写明线上 rev。

## 嵌入图

线上的图表(widget)导不出数据,`embeds.json` 按 embed 的 `ref` 存一张对应的表格。现在只有延迟图 `node/e832ee8f-4219`。线上改了图里的行,要同时改这里。

## 转换规则

- 标题层级和线上一致:H1 标题,H2 章,H3 小节,H4 核心工作卡片。目录只列 H2 和 H3。
- 每个标题和每个被文内链接指向的块,前面加 `<a name="b<编号>"></a>`;文内链接改成指向这个锚点。
- 下拉 chip 写成选项名,日期 chip 写成日期;@ 提及不导出,署名行只留日期。
- 表格单元格里的多段用 `<br>` 连接。
